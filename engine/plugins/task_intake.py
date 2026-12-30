#!/usr/bin/env python3
# -*- coding: ascii -*-
"""task_intake: coordination-native before_intake plugin (zero-LLM assembly).

This face is the before_intake slot plugin of the coordination engine.  It
reads the unified corpus index, matches the task card's symptoms/keywords
against the document records by pure mechanical lookup, and emits the
assembled zeroth-step four-gate block plus the channel proposal plus one
task_ledger row.  Zero LLM: every output is a deterministic function of
(task_card bytes, index bytes, ledger bytes).  Pure stdlib, zero network,
zero subprocess (the selftest drives the same functions the CLI drives,
in-process).

Plugin contract
---------------
    SLOT     = "before_intake"          (engine plugin slot, rwf_spec.py
                                         PLUGIN_SLOTS)
    intake(task_card) -> {"zeroth_step_block": dict,
                          "channel": dict,
                          "ledger_row_id": str}

Registration is the engine's own rule (engine/rwf_spec.py, plugins section):
an entry under plugins.before_intake is either a face name bound through the
engine plugin registry at load, or an existing script path checked as-is
(absolute) or against the spec file's directory (relative).  At every stage
the resolution order is registered-plugin-first with built-in fallback; the
stage-by-stage annotation lives in the sibling README.md (the openness
contract of this directory).

This face is registered as the script-path entry "task_intake.py" under
plugins.before_intake in the sibling registry.json (kind rwf-plugins/1,
engine/plugins/registry.py).  Dual protocol, one implementation (the
prm_close.py run()/HOOK() precedent of this directory):
    run(context)     the registry's script-plugin protocol: a JSON-able
                     dict {"task_card": {...}} plus optional {"index",
                     "ledger", "top", "allow_empty"} in, the new stage
                     context out.  A bad context raises the usage error
                     family; the registry turns a raise into its loud
                     PL-R red naming this plugin and the slot (fail-loud
                     by contract, no second chance).
    HOOK(ctx)        the runner hook protocol (engine/rwf_run.py
                     _run_hooks: getattr(module, "HOOK"), engine line
                     501): returns {"verdict": "ok"|"red", "note": ...}.
                     Never raises through the hook door; a red verdict
                     is a value the engine turns into its RW-C7-HOOK-RED
                     red line.  Without this adapter a wave spec listing
                     this file died at RW-E-HOOK-SHAPE (the registry
                     declares the run() protocol, the runner only loads
                     module.HOOK -- fixed at fullrepair-20261213).

Task card contract (strict shape; unknown keys are usage faults)
----------------------------------------------------------------
    {
      "task_id":       required, non-empty ASCII string,
      "goal":          required, non-empty string (becomes ledger goal_ref),
      "symptoms":      optional, list of strings,
      "keywords":      optional, list of strings,
      "text":          optional, string (extra matching material),
      "artifact_types": optional, list drawn from ["A", "B", "C"]
                        (default: all three),
      "read_paths":    optional, list of non-empty strings (gate 3
                        named-paths passthrough),
      "budget":        optional, finite number > 0 or the literal string
                        "unspecified" (default "unspecified"),
      "ts_kind":       optional string matching ^[a-z0-9][a-z0-9._-]*$
                        (default "runtime-utc"; a KIND token, never a
                        timestamp value),
      "channel_hints": optional, list of strings (exception-check hints),
      "heavy_class":   optional, one of HEAVY_CLASS_TOKENS (a managed
                        heavy order triggers the design-recipe gate),
      "recipe":        optional, JSON object (the design recipe the gate
                        validates; see check_design_recipe),
      "recipe_profile": optional, one of RECIPE_PROFILES -- the explicit
                        profile naming the required-field set ("n4-forge"
                        | "leafify-split" | "filter-only"); when absent
                        the profile is derived from heavy_class, the
                        managed route tokens, or the N4 stage tag,
      "route_decision": optional string, the upstream orchestrator/
                        classification route decision token; a managed
                        heavy token (ExtractFilterA / PrintBlockPrune /
                        LeafifySplit / AlgorithmSwitch and their folded
                        gate-class forms) also triggers the recipe gate,
      "prescription":  optional string, same role and vocabulary as
                        route_decision (the two names are accepted
                        spellings of one field)
    }

Zeroth-step four-gate block (gate order fixed)
----------------------------------------------
    gate 1  skills list  -- matched skill records + the skills fields of
            every matched record + matched routing scenarios; carries the
            fixed skills_get fallback note (Skill tool first, rocqwash
            skills_get MCP face as the fallback, missing load registered
            loudly -- never silent).
    gate 2  cards        -- top-matched records of category "card", each
            with abs_path + source_path (path+line) + md5 (the card is not
            truth: disk wins over the card face, named on conflict).
    gate 3  docs         -- the card's own named read_paths (passthrough)
            + top-matched records of categories doc/process/terminology.
    gate 4  constraints  -- the corpus constraint atoms grouped by
            artifact-type families A/B/C, ending with the fixed typed
            declaration template (skillsLoaded / cardsRead / standards;
            a missing or fabricated declaration rejects the order
            mechanically).

Constraint family provenance (honest registration)
--------------------------------------------------
The A/B/C family labels are named by the dispatching ask; NO on-disk
canonical defines them (corpus scan at build time: zero class-form hits;
the only A/B/C tokens in the corpus are confidence grades and AI-flavor
grades -- unrelated).  The mapping below is therefore THIS face's
documented binding rule, keyed on the constraint atoms' own keyword faces,
revisable by the registry owner without a code change; it is registered as
a standing GAP row inside every emitted block so no consumer mistakes it
for corpus-grounded law:

    A  code faces (.v / .Lean / .py)          rule faces: .v .Lean
       (statements) (carrier) Reals Prop (axiom) Admitted admit sorry
       kernel (header) (leaf) (extraction face)
    B  book and roster faces (order.txt / _CoqProject / manifests /
       rosters)                                rule faces: (roster) roster
       registry order.txt _CoqProject manifest (register book)
    C  prose and output-text faces (language gate)  rule faces:
       (language gate) CJK English (comment) (jargon) AI flavor (filler)
       (output text) (header)

(atoms may bind several families; coverage of every atom is asserted in the
selftest, and an unassigned atom would land in the honest "unassigned"
list, never dropped silently)

Channel proposal
----------------
Default = the workflow form (workflow-mode.jsonl WFM-R3-01: CreateWorkflow
mandated), plus the six exception checks of the dispatch ruling.  Five of
the six are corpus-grounded (workflow-mode.jsonl WFM-R3-02); the ruling
header counts six while the corpus ask names five and the sixth criterion
has no on-disk canonical text -- it is registered as GAP-[ROUND3] and can
never match until a canonical text lands.  Each check reports matched /
matched_on mechanically from the card's channel_hints and task text.  The
dispatcher owns the final route call; this proposal is assembled data.

Index resolution
----------------
    --index PATH  >  env ROCWASH_TASK_INTAKE_INDEX  >  (none)

There is NO built-in default index path: the round-3 corpus lives outside
this repository, so the old machine-pinned absolute default was a hosted
environment landmine (the skill_query 90fac64 incident class, repaired
fullrepair-20261213).  No --index and no env var is a usage fault (rc 2)
naming ROCWASH_TASK_INTAKE_INDEX; an index that resolves but cannot
serve is the rc-7 empty-index fault (below), never a silent green.

Empty-index fault (fullrepair-20261213, silent-degrade upgrade)
---------------------------------------------------------------
    A configured index that is absent / unreadable / unusable used to be
    downgraded silently: a green SKIP-GAP artifact with only a GAP row
    went out and rc stayed 0.  It now fails loud with rc=7 naming the
    gap, BEFORE any ledger row is written (the ledger records settled
    routes; a retry after the index is restored appends the honest row,
    so the refusal cannot poison the route record).  The explicit
    --allow-empty flag (CLI) / "allow_empty" context key (run + HOOK
    protocols) is the one sanctioned green path for an unusable index:
    the block is then emitted with status "SKIP-GAP" carrying the
    GAP-[ROUND3]-INTAKE-INDEX row, the ledger route records the gap
    suffix, and the CLI prints a BELL line naming the skip (loud, never
    silent).

Exit codes
----------
    0  intake assembled (GREEN, or SKIP-GAP behind an explicit
        --allow-empty: the skip is a value, not a failure)
    2  usage fault (bad task card, bad argument, index unconfigured;
        field named)
    7  empty-index fault (configured index missing / unreadable /
        unusable; --allow-empty not given)
    9  ledger-side fault (the ledger leg refused; the intake cannot
        honestly claim a ledger_row_id without one)

Determinism: no clock in the logic (the intake path always supplies an
explicit task_id, so the ledger never mints); same inputs -> byte-identical
canonical JSON.  No timestamp, run id, or counter is ever baked into the
emitted block (selftest-vector screened, the rwf_spec R2 volatile discipline).
"""

import argparse
import json
import os
import re
import sys

# The ledger leg is a required sibling face in this same directory.  In
# isolated mode (python -I) the script directory is not prepended to
# sys.path, so the plugin pins its own directory explicitly (its own
# write-scoped directory, never an untrusted data directory).
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import task_ledger

FACE = "task_intake"
SLOT = "before_intake"
BLOCK_VERSION = "task-intake-zeroth-step/1"
CHANNEL_VERSION = "task-intake-channel/1"
RC_OK = 0
RC_USAGE = 2
RC_EMPTY = 7
RC_LEDGER = 9

# No built-in default index path (path-law v0.6(3): the machine-pinned
# absolute default was a hosted-environment landmine, the skill_query
# 90fac64 incident class).  Resolution is --index > env > None; an
# unconfigured index is a usage fault naming the env var, a configured
# but unusable index is the rc-7 empty-index fault.
ENV_INDEX = "ROCWASH_TASK_INTAKE_INDEX"

CARD_REQUIRED = ("task_id", "goal")
CARD_OPTIONAL = ("symptoms", "keywords", "text", "artifact_types",
                 "read_paths", "budget", "ts_kind", "channel_hints",
                 "heavy_class", "recipe", "recipe_profile",
                 "route_decision", "prescription")
CARD_KEYS = CARD_REQUIRED + CARD_OPTIONAL

# Heavy-piece managed classes (the wave RW-UPG8-20261225 mount B item
# B-1 vocabulary, INPUT 3.3 lines 301-311).  A task order in one of
# these classes - or carrying an explicit N4 stage tag in its matching
# material - must bring a design recipe or the intake refuses the order
# mechanically (no recipe, no forge).
HEAVY_CLASS_TOKENS = ("leafify-split", "recast-leaf", "n4-forge")
RECIPE_FIELDS = ("statement", "lemma_chain", "key_tactics")
RECIPE_GAP_ID = "E-RECIPE-MISSING"
N4_TAG_RE = re.compile(r"\bn4\b")

# Recipe-gate upgrade (the RW-GOVGATES-20261225 wave B-2 face, work
# order 4.3.1).  Three profiles name the required-field sets: the full
# three-field set for N4 forging and leafify splitting, the reduced set
# for pure certificate-filter / print-strip orders (whose lemma_chain is
# exempt so a filter task is never stalled by an inapplicable field).
RECIPE_PROFILES = ("n4-forge", "leafify-split", "filter-only")
NUMERIC_NA_PREFIX = "not-applicable"
# The managed route-decision tokens (upstream orchestrator decision
# vocabulary; CamelCase tickets and folded gate-class spellings) that
# force the recipe gate without any card-side heavy_class.  Each maps
# to its recipe profile; AlgorithmSwitch forges real mathematics, so it
# takes the full n4-forge set.
MANAGED_ROUTE_PROFILES = {
    "extractfiltera": "filter-only",
    "extract-filter-a": "filter-only",
    "printblockprune": "filter-only",
    "print-block-prune": "filter-only",
    "leafifysplit": "leafify-split",
    "leafify-split": "leafify-split",
    "algorithmswitch": "n4-forge",
    "algorithm-switch": "n4-forge",
}
# The canonical tactic vocabulary (mirrors proof_parse.TAC_KIND_MAP of
# verify/heavy_gate/proof_parse.py:36-44, the grading face's own table,
# read as the parsing canon; engine plugins stay stdlib-standalone so
# the table is folded here instead of imported) plus the explicitly
# registered whitelist tactic "intro" (the intros-family singular the
# frozen recipe vectors spell).
TAC_KIND_MAP = {
    "vm_compute": "vm_compute", "reflexivity": "reflexivity",
    "exact": "exact", "lia": "lia", "Lqa": "Lqa", "omega": "omega",
    "intuition": "intuition", "induction": "induction", "elim": "induction",
    "destruct": "destruct", "rewrite": "rewrite", "apply": "apply",
    "unfold": "unfold", "contradiction": "contradiction",
    "assert": "assert", "have": "assert", "exists": "exists",
    "intros": "intros", "auto": "auto", "assumption": "assumption",
}
TAC_WHITELIST = ("intro",)
# Coq identifier / qualified name grammar (work order 4.3.1)
COQ_IDENT_RE = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_']*(\.[A-Za-z_][A-Za-z0-9_']*)*$")
# subcodes riding the reason field of an E-RECIPE-MISSING row (the
# gap_id stays stable for existing consumers)
RECIPE_SUB_STATEMENT = "E-RECIPE-INVALID-STATEMENT"
RECIPE_SUB_LEMMA = "E-RECIPE-INVALID-LEMMA"
RECIPE_SUB_TACTIC = "E-RECIPE-INVALID-TACTIC"
RECIPE_SUB_NUMERIC = "E-RECIPE-NUMERIC-PATH"
RECIPE_SUB_DRIVER = "E-RECIPE-DRIVER-MISSING"

FAMILY_LETTERS = ("A", "B", "C")
FAMILY_LABELS = {
    "A": "code faces (.v / .Lean / .py)",
    "B": "book and roster faces (order.txt / _CoqProject / manifests / rosters)",
    "C": "prose and output-text faces (language gate)",
}
FAMILY_RULES = {
    "A": (".v", ".Lean", "\u8bed\u53e5\u9762", "\u8f7d\u4f53", "Reals",
          "Prop", "\u516c\u7406", "Admitted", "admit", "sorry", "kernel",
          "\u5934\u6ce8", "\u53f6", "\u63d0\u53d6\u9762"),
    "B": ("\u540d\u518c", "roster", "registry", "order.txt", "_CoqProject",
          "manifest", "\u767b\u8bb0\u518c"),
    "C": ("\u8bed\u8a00\u95f8", "CJK", "\u82f1\u6587", "\u6ce8\u91ca",
          "\u9ed1\u8bdd", "AI \u5473", "\u586b\u5145\u8bcd",
          "\u4ea7\u51fa\u6587\u672c", "\u5934\u6ce8"),
}
FAMILY_PROVENANCE_NOTE = (
    "The A/B/C family labels are named by the dispatching ask; no on-disk "
    "canonical defines them (corpus class-form scan: zero hits; corpus A/B/C "
    "tokens are confidence and AI-flavor grades, unrelated). The grouping is "
    "this face's documented binding rule keyed on the constraint atoms' own "
    "keyword faces; registered as GAP-[ROUND3]-INTAKE-ABC-FAMILY so no "
    "consumer mistakes it for corpus-grounded law.")
FAMILY_GAP_ID = "GAP-[ROUND3]-INTAKE-ABC-FAMILY"
INDEX_GAP_ID = "GAP-[ROUND3]-INTAKE-INDEX"

SKILLS_FALLBACK_NOTE = (
    "Each skill loads through the Skill tool first; when the Skill tool "
    "cannot load it (sub-agent skill-listing gap), fetch the skill face "
    "through the rocqwash skills_get MCP tool as the fallback; when both "
    "fail, register the missing load loudly in the reply (never silent).")

DECLARATION_TEMPLATE = (
    "Zeroth step declaration (gate 4 of 4): the first reply must declare "
    "'zeroth step: skills loaded + cards read' with the typed fields "
    "skillsLoaded (actual load result per skill, misses loud), cardsRead "
    "(card paths + read dates, misses loud), standards (skill criteria "
    "adopted + card paths + dates). A missing or fabricated declaration "
    "rejects the task order mechanically. Machine-checkable form (the "
    "zeroth_decl_check validator, mount B B-2): under "
    "skillsLoaded, one line per skill '- <name>: loaded' / "
    "'- <name>: absent', each loaded line optionally carrying "
    "skill_md5=<32 lowercase hex> measured from "
    "<skills_dir>/<name>/SKILL.md; an explicit skill_md5 that "
    "mismatches the disk is the hard E-SKILL-MD5-MISMATCH refusal and a "
    "loaded skill absent from disk is the hard E-SKILL-PHANTOM refusal; "
    "the legacy format without skill_md5 is a format-incomplete warning, "
    "not a hard refusal.")

CHANNEL_BASIS = (
    "workflow-mode.jsonl WFM-R3-01: the default channel is the workflow "
    "form (CreateWorkflow mandated; dispatch preference canonical :27-29).")
CHANNEL_NOTE = (
    "The dispatcher owns the final route call; this proposal is assembled "
    "data (zero LLM). Route recorded on the task_ledger row per the exp_port "
    "idempotent seen-set contract.")
SIX_EXCEPTION_CHECKS = (
    {"id": "EXC-1",
     "criterion": "single-point Q&A / single-leaf one-shot hit -> direct "
                  "dispatch without a workflow",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 "
                   "(dispatch preference :143/:39)",
     "hints": ("single-qa", "one-shot", "single point", "one leaf",
               "\u5355\u70b9\u95ee\u7b54", "\u5355\u53f6")},
    {"id": "EXC-2",
     "criterion": "pure-verdict free-seat work -> free-pool direct dispatch",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 title "
                   "(dispatch preference :45/:68)",
     "hints": ("free-seat", "free pool", "\u7eaf\u5224\u8bfb",
               "\u514d\u8d39\u5e2d")},
    {"id": "EXC-3",
     "criterion": "receiver-environment form -> no local launch; ship the "
                  "env-shaped install lines instead",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 (the mu-gap verdict "
                   "memory card, line 32; exact path rides the corpus "
                   "atom's source field)",
     "hints": ("receiver-env", "\u63a5\u6536\u673a\u73af\u5883",
               "\u4e0d\u672c\u5730\u53d1\u5c04")},
    {"id": "EXC-4",
     "criterion": "resumable in-flight work -> resume, not rebuild",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 "
                   "(dispatch preference :70/:86)",
     "hints": ("resume", "in-flight", "\u5728\u98de\u53ef\u7eed",
               "\u7eed\u8dd1")},
    {"id": "EXC-5",
     "criterion": "probe-grade mechanical work -> direct zero-model "
                  "execution (world.run / slow channel)",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 "
                   "(dispatch preference canonical :99)",
     "hints": ("probe", "\u63a2\u9488\u7ea7", "zero-model",
               "\u673a\u68b0\u76f4\u627f")},
    {"id": "EXC-6",
     "criterion": "SIXTH CHECK UNREGISTERED: the ruling header counts six "
                  "while the corpus ask names five; the sixth criterion has "
                  "no on-disk canonical text. Registered as GAP-[ROUND3] "
                  "(workflow-mode.jsonl WFM-R3-02). This check can never "
                  "match until a canonical text lands.",
     "source_ref": "workflow-mode.jsonl WFM-R3-02 (GAP-[ROUND3] row)",
     "hints": ()},
)

TS_KIND_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# Volatile-value screen patterns (rwf_spec R2 discipline, ASCII forms).
# Calibration of the counter family against rwf_spec's lexical form: a
# match adjacent to identifier punctuation (brackets, hyphen, underscore,
# slash, dot, alnum) is an identifier fragment (the registered
# GAP-[ROUND3] rows, round1-2-discussion ids), not a free counter, so it
# is exempt; free-standing "round 3:" prose counters still trip.
_ID_ADJ = r"[A-Za-z0-9_\[\]\-/\.]"
VOLATILE_RES = (re.compile(r"\b20\d{6}\b|\b20\d{2}-\d{2}-\d{2}\b"),
                re.compile(r"\bdwfrun-[0-9a-f]{6,}\b|\brun[# ]?\d{4,}\b",
                           re.IGNORECASE),
                re.compile(r"(?<!%s)(?:round|attempt|iter|rev)[ -]?\d+"
                           r"(?!%s)" % (_ID_ADJ, _ID_ADJ), re.IGNORECASE))
SKIP_ROUTE_SUFFIX = "+GAP-ROUND3-INTAKE-INDEX"
DOC_CATEGORIES = ("doc", "process", "terminology")


class IntakeUsageError(Exception):
    """Bad task card or argument; callers exit 2 with the field named."""


class IntakeIndexEmptyError(Exception):
    """A configured index that cannot serve (missing / unreadable /
    unusable); callers exit 7 with the gap named.  The one sanctioned
    green path is the explicit allow_empty flag, which turns this fault
    into a SKIP-GAP value plus a BELL line (never silent)."""

    rc = RC_EMPTY

    def __init__(self, message, gap=None):
        Exception.__init__(self, message)
        self.gap = gap


class IntakeLedgerError(Exception):
    """The ledger leg refused; callers exit 9 (no honest row id exists)."""


def _fault(message):
    sys.stderr.write("FAULT task_intake: %s\n" % message)
    sys.exit(RC_USAGE)


def canonical_json(obj):
    """Deterministic serialization for equality and output."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)


def resolve_index(explicit=None):
    """Index path: --index arg > env var > None (no built-in default)."""
    if explicit:
        return explicit
    return os.environ.get(ENV_INDEX) or None


def load_index(path):
    """Load the corpus index; returns (records, routing, index_ref, gap).

    records is a list of document-record dicts (possibly empty), routing is
    the mcp_routing list (possibly empty), index_ref describes the source,
    gap is None on success or {"gap_id", "kind", "reason"} on skip.  The
    caller decides the gap's fate: intake() raises the rc-7 empty-index
    fault unless the caller passed the explicit allow_empty flag, in
    which case the gap rides the SKIP-GAP block (never a silent green).
    """
    if not os.path.isfile(path):
        return [], [], None, {
            "gap_id": INDEX_GAP_ID,
            "kind": "index-missing",
            "reason": "unified index not present at %s" % path,
        }
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        index = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return [], [], None, {
            "gap_id": INDEX_GAP_ID,
            "kind": "index-unreadable",
            "reason": "index bytes not valid UTF-8 JSON at %s: %s"
                      % (path, exc),
        }
    if not isinstance(index, dict):
        return [], [], None, {
            "gap_id": INDEX_GAP_ID,
            "kind": "index-unusable",
            "reason": "index root is not a JSON object at %s" % path,
        }
    documents = index.get("documents")
    routing = index.get("mcp_routing", [])
    if not isinstance(documents, list) or not documents:
        return [], [], None, {
            "gap_id": INDEX_GAP_ID,
            "kind": "index-unusable",
            "reason": "index carries no usable documents list at %s" % path,
        }
    records = [doc for doc in documents if isinstance(doc, dict)
               and isinstance(doc.get("id"), str)]
    routing = [r for r in routing if isinstance(r, dict)]
    index_ref = {
        "path": path,
        "schema_verbatim": index.get("schema"),
        "built_at_verbatim": index.get("built_at"),
        "records_loaded": len(records),
        "records_declared": index.get("total_docs"),
    }
    return records, routing, index_ref, None


def task_text(card):
    """Concatenated matching material of one task card."""
    parts = [card["goal"]]
    for key in ("symptoms", "keywords"):
        parts.extend(str(v) for v in card.get(key) or [])
    if card.get("text"):
        parts.append(card["text"])
    return "\n".join(parts).lower()


def task_tokens(text):
    """Significant tokens: ASCII words >= 4 chars + CJK runs >= 2 chars."""
    tokens = set(re.findall(r"[a-z0-9_]{4,}", text))
    tokens.update(re.findall(r"[\u4e00-\u9fff]{2,}", text))
    return tokens


def score_record(record, text, tokens):
    """Mechanical score: keyword/symptom containment both directions."""
    score = 0
    hit_bits = []
    kws = [k for k in (record.get("keywords") or []) if isinstance(k, str)]
    syms = [s for s in (record.get("symptoms") or []) if isinstance(s, str)]
    kw_hits = [k for k in kws if len(k) >= 2 and k.lower() in text]
    sym_hits = [s for s in syms if s.lower() in text]
    score += 3 * len(kw_hits) + 2 * len(sym_hits)
    if kw_hits or sym_hits:
        hit_bits.append("record-side")
    blob = " ".join(kws + syms).lower()
    title = record.get("title") or ""
    summary = record.get("summary") or ""
    tok_hits = [t for t in tokens if t in blob]
    if tok_hits:
        score += 2 * len(tok_hits)
        hit_bits.append("task-token")
    if title and title.lower() in text:
        score += 2
        hit_bits.append("title")
    if summary and summary.lower() in text:
        score += 1
        hit_bits.append("summary")
    if score <= 0:
        return None
    return {"score": score, "kw_hits": kw_hits, "sym_hits": sym_hits,
            "tok_hits": tok_hits, "hit_bits": hit_bits}


def ranked(records, text, tokens):
    """Scored records, deterministic order: score desc, then id asc."""
    out = []
    for record in records:
        verdict = score_record(record, text, tokens)
        if verdict is not None:
            out.append((record, verdict))
    out.sort(key=lambda pair: (-pair[1]["score"], pair[0].get("id", "")))
    return out


def _record_entry(record, verdict):
    return {
        "id": record.get("id"),
        "title": record.get("title"),
        "category": record.get("category"),
        "abs_path": record.get("abs_path"),
        "source_path": record.get("source_path"),
        "md5": record.get("md5"),
        "score": verdict["score"],
        "matched_on": verdict["hit_bits"],
    }


def _skills_of(record):
    return [s for s in (record.get("skills") or []) if isinstance(s, str)]


def build_skills_gate(records, routing, text, tokens):
    """Gate 1: ordered skill union over matched records and scenarios."""
    union = {}
    for record, _verdict in ranked(records, text, tokens):
        for skill in _skills_of(record):
            union.setdefault(skill, []).append(record.get("id"))
    scenario_hits = []
    for entry in routing:
        symptoms = [s for s in (entry.get("symptoms") or [])
                    if isinstance(s, str)]
        hit = [s for s in symptoms if s.lower() in text]
        if hit:
            scenario_hits.append(entry)
            for skill in entry.get("skills") or []:
                union.setdefault(skill, []).append(
                    "mcp_routing:%s" % entry.get("scenario", "?")[:24])
    skills = [{"skill": name, "via": ids} for name, ids in union.items()]
    return {
        "note": SKILLS_FALLBACK_NOTE,
        "skills": skills,
        "routing_scenarios_hit": len(scenario_hits),
    }


def family_of(record):
    """Families one constraint record binds, per FAMILY_RULES (ordered A/B/C)."""
    blob = json.dumps({"k": record.get("keywords"),
                       "s": record.get("symptoms"),
                       "t": record.get("title"),
                       "m": record.get("summary")},
                      ensure_ascii=True).lower()
    blob = blob.encode("ascii", "backslashreplace").decode("ascii")
    families = []
    for letter in FAMILY_LETTERS:
        for face in FAMILY_RULES[letter]:
            probe = face.encode("ascii", "backslashreplace").decode("ascii").lower()
            if probe in blob:
                families.append(letter)
                break
    return families


def build_constraints_gate(records, artifact_types):
    """Gate 4: constraint atoms grouped by artifact-type family."""
    constraints = [r for r in records if r.get("category") == "constraint"]
    sections = {}
    unassigned = []
    for record in constraints:
        families = family_of(record)
        if not families:
            unassigned.append(record.get("id"))
        for letter in families:
            if letter in artifact_types:
                sections.setdefault(letter, []).append({
                    "id": record.get("id"),
                    "title": record.get("title"),
                    "abs_path": record.get("abs_path"),
                    "source_path": record.get("source_path"),
                    "md5": record.get("md5"),
                })
    return {
        "families": {letter: {"label": FAMILY_LABELS[letter],
                              "atoms": sections.get(letter, [])}
                     for letter in artifact_types},
        "unassigned_ids": unassigned,
        "provenance_note": FAMILY_PROVENANCE_NOTE,
        "provenance_gap": FAMILY_GAP_ID,
    }


def build_channel(card, text):
    """Channel proposal: workflow default + six exception checks."""
    hints = [h.lower() for h in (card.get("channel_hints") or [])
             if isinstance(h, str)]
    checks = []
    for check in SIX_EXCEPTION_CHECKS:
        matched_on = []
        for hint in check["hints"]:
            probe = hint.lower()
            if probe in text or probe in hints:
                matched_on.append(hint)
        checks.append({
            "id": check["id"],
            "criterion": check["criterion"],
            "source_ref": check["source_ref"],
            "matched": bool(matched_on),
            "matched_on": matched_on,
        })
    return {
        "version": CHANNEL_VERSION,
        "mode": "workflow",
        "basis": CHANNEL_BASIS,
        "exceptions": checks,
        "note": CHANNEL_NOTE,
    }


def _validate_card(card):
    """Strict card shape; raises IntakeUsageError with the field named."""
    if not isinstance(card, dict):
        raise IntakeUsageError("task_card must be a JSON object")
    for key in card:
        if key not in CARD_KEYS:
            raise IntakeUsageError("unknown task_card key %r (strict shape: "
                                   "the contract fixes the key set)" % key)
    task_id = card.get("task_id")
    if not (isinstance(task_id, str) and task_id and all(ord(c) < 128
                                                         for c in task_id)):
        raise IntakeUsageError(
            "task_card.task_id must be a non-empty ASCII string, got %r"
            % (task_id,))
    if not TASK_ID_RE.match(task_id):
        raise IntakeUsageError(
            "task_card.task_id %r violates the grammar "
            "^[A-Za-z0-9][A-Za-z0-9._-]*$" % (task_id,))
    goal = card.get("goal")
    if not (isinstance(goal, str) and goal != ""):
        raise IntakeUsageError(
            "task_card.goal must be a non-empty string, got %r" % (goal,))
    for key in ("symptoms", "keywords", "read_paths", "channel_hints"):
        value = card.get(key)
        if value is None:
            continue
        if not isinstance(value, list) or any(not isinstance(v, str) or v == ""
                                              for v in value):
            raise IntakeUsageError(
                "task_card.%s must be a list of non-empty strings, got %r"
                % (key, value))
    if card.get("text") is not None and not isinstance(card["text"], str):
        raise IntakeUsageError("task_card.text must be a string, got %r"
                               % (card["text"],))
    types = card.get("artifact_types")
    if types is not None:
        if (not isinstance(types, list) or not types
                or any(t not in FAMILY_LETTERS for t in types)):
            raise IntakeUsageError(
                "task_card.artifact_types must be a non-empty list drawn "
                "from %s, got %r" % (str(FAMILY_LETTERS), types))
    budget = card.get("budget")
    if budget is not None:
        if not task_ledger.valid_budget(budget):
            raise IntakeUsageError(
                "task_card.budget must be a finite number > 0 or the literal "
                "string 'unspecified', got %r" % (budget,))
    ts_kind = card.get("ts_kind")
    if ts_kind is not None and not (isinstance(ts_kind, str)
                                    and TS_KIND_RE.match(ts_kind)):
        raise IntakeUsageError(
            "task_card.ts_kind must match ^[a-z0-9][a-z0-9._-]*$, got %r"
            % (ts_kind,))
    heavy_class = card.get("heavy_class")
    if heavy_class is not None and heavy_class not in HEAVY_CLASS_TOKENS:
        raise IntakeUsageError(
            "task_card.heavy_class must be one of %s when present, got %r"
            % (str(HEAVY_CLASS_TOKENS), heavy_class))
    profile = card.get("recipe_profile")
    if profile is not None and profile not in RECIPE_PROFILES:
        raise IntakeUsageError(
            "task_card.recipe_profile must be one of %s when present, got "
            "%r" % (str(RECIPE_PROFILES), profile))
    for key in ("route_decision", "prescription"):
        value = card.get(key)
        if value is not None and not (isinstance(value, str) and value != ""):
            raise IntakeUsageError(
                "task_card.%s must be a non-empty string when present, got "
                "%r" % (key, value))
    recipe = card.get("recipe")
    if recipe is not None and not isinstance(recipe, dict):
        raise IntakeUsageError(
            "task_card.recipe must be a JSON object when present, got %s"
            % type(recipe).__name__)


def _recipe_profile(task_card):
    """(profile, source) for the design-recipe gate; profile None means
    the order is not heavy and the gate does not apply.

    Sources, in precedence order: an explicit recipe_profile (the
    dispatching ask names the required set itself), the managed
    heavy_class token, the managed route-decision token
    (route_decision / prescription - the third trigger form, so an
    upstream ExtractFilterA/LeafifySplit/AlgorithmSwitch classification
    can never shed the gate by omitting the card-side labels), and the
    N4 stage tag in the matching material."""
    explicit = task_card.get("recipe_profile")
    if explicit is not None:
        return explicit, "recipe_profile"
    heavy_class = task_card.get("heavy_class")
    if heavy_class in ("n4-forge", "recast-leaf"):
        return "n4-forge", "heavy_class"
    if heavy_class == "leafify-split":
        return "leafify-split", "heavy_class"
    route = task_card.get("route_decision")
    route_key = "route_decision"
    if not (isinstance(route, str) and route != ""):
        route = task_card.get("prescription")
        route_key = "prescription"
    if isinstance(route, str):
        folded = route.strip().lower().replace("_", "-").replace(" ", "-")
        profile = MANAGED_ROUTE_PROFILES.get(folded)
        if profile is not None:
            return profile, route_key
    if N4_TAG_RE.search(task_text(task_card)) is not None:
        return "n4-forge", "n4-tag"
    return None, "not-heavy"


def _is_heavy_task(task_card):
    """True when the design-recipe gate applies: a managed heavy class,
    a managed route decision, an explicit recipe_profile, or an N4
    stage tag in the matching material (the three trigger forms)."""
    return _recipe_profile(task_card)[0] is not None


def _nonempty_recipe_list(value):
    if isinstance(value, str):
        return value != ""
    if isinstance(value, list):
        return bool(value) and all(isinstance(v, str) and v != ""
                                   for v in value)
    return False


def _statement_prop_form(value):
    """(None, '') when the statement holds the n4-forge shape; else
    (RECIPE_SUB_STATEMENT, reason).  The shape: a non-empty string with
    balanced parentheses that is not pure tactic text (a statement made
    only of canonical tactic words reads as tactic text, never a
    proposition - the work order 4.3.1 rule)."""
    if not isinstance(value, str) or not value.strip():
        return RECIPE_SUB_STATEMENT, "statement is missing or empty"
    if value.count("(") != value.count(")"):
        return RECIPE_SUB_STATEMENT, "statement parentheses are unbalanced"
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_']*", value)
    canon = {c.lower() for c in TAC_KIND_MAP} | {c.lower()
                                                 for c in TAC_WHITELIST}
    if words and all(w.lower() in canon for w in words):
        return (RECIPE_SUB_STATEMENT,
                "statement is pure tactic text, not a proposition")
    return None, ""


def _lemma_chain_problem(value, profile):
    """(subcode or None, reason) for the lemma_chain field under the
    profile's required set."""
    if profile == "filter-only":
        # exempt: absent, empty, or the explicit not-applicable note
        if value is None or value == "" or value == []:
            return None, ""
        if isinstance(value, str):
            if value.strip().startswith(NUMERIC_NA_PREFIX):
                return None, ""
            return (RECIPE_SUB_LEMMA,
                    "lemma_chain on a filter-only order must be empty or "
                    "the 'not-applicable: <reason>' note, got %r" % value)
        if isinstance(value, list):
            bad = [v for v in value if not (isinstance(v, str)
                                            and COQ_IDENT_RE.match(v))]
            if bad:
                return (RECIPE_SUB_LEMMA,
                        "lemma_chain entries are not Coq qualified "
                        "identifiers: %s" % ", ".join(map(repr, bad[:4])))
            return None, ""
        return (RECIPE_SUB_LEMMA,
                "lemma_chain must be a string or a list of strings, got %s"
                % type(value).__name__)
    # n4-forge / leafify-split: a non-empty list, every entry a Coq
    # qualified identifier (work order 4.3.1 regex)
    if not isinstance(value, list) or not value \
            or any(not isinstance(v, str) or v == "" for v in value):
        return (RECIPE_SUB_LEMMA,
                "lemma_chain must be a non-empty list of strings")
    bad = [v for v in value if not COQ_IDENT_RE.match(v)]
    if bad:
        return (RECIPE_SUB_LEMMA,
                "lemma_chain entries are not Coq qualified identifiers: %s"
                % ", ".join(map(repr, bad[:4])))
    return None, ""


def _key_tactics_problem(value, required):
    """(subcode or None, reason) for key_tactics: each item's first word
    must be a canonical tactic (TAC_KIND_MAP) or a registered whitelist
    tactic."""
    if not _nonempty_recipe_list(value):
        if not required and (value is None or value == "" or value == []):
            return None, ""
        return (RECIPE_SUB_TACTIC,
                "key_tactics must be a non-empty string or list of "
                "strings")
    items = [value] if isinstance(value, str) else list(value)
    canon = set(TAC_KIND_MAP) | set(TAC_WHITELIST)
    bad = [item for item in items
           if not isinstance(item, str)
           or not re.match(r"[A-Za-z_][A-Za-z0-9_']*", item.strip())
           or item.strip().split(None, 1)[0] not in canon]
    if bad:
        return (RECIPE_SUB_TACTIC,
                "key_tactics entries must open with a canonical tactic "
                "(TAC_KIND_MAP or the registered whitelist %s); offending "
                "entries: %s"
                % (", ".join(TAC_WHITELIST),
                   ", ".join(map(repr, bad[:4]))))
    return None, ""


def _numeric_check_problem(value):
    """(subcode or None, reason) for numeric_check: the literal
    'not-applicable[: reason]' note, or a path that must already exist
    on disk (preflight existence, before any execution)."""
    if value is None:
        return None, ""
    if not isinstance(value, str) or value == "":
        return (RECIPE_SUB_NUMERIC,
                "numeric_check must be a non-empty string")
    if (value.strip() == NUMERIC_NA_PREFIX
            or value.strip().startswith(NUMERIC_NA_PREFIX + ":")):
        return None, ""
    if not os.path.isfile(value):
        return (RECIPE_SUB_NUMERIC,
                "numeric_check path does not exist on disk (preflight "
                "existence): %r" % value)
    return None, ""


def check_design_recipe(task_card, block):
    """The design-recipe gate (mount B B-1; profile-aware as of the
    RW-GOVGATES-20261225 wave, work order 4.3.1).

    Heavy orders (a managed heavy_class, a managed route decision, an
    explicit recipe_profile, or an N4 stage tag) must carry a recipe
    object satisfying the profile's required set:
      n4-forge / leafify-split - statement (non-empty, balanced
        parentheses, proposition form, never tactic-only text),
        lemma_chain (non-empty list of Coq qualified identifiers),
        key_tactics (each item opens with a canonical tactic);
      filter-only - statement (the target module/certificate names) and
        a driver / target_files list; lemma_chain is exempt (absent,
        empty, or the 'not-applicable: <reason>' note).
    numeric_check (both sets): the not-applicable note or an existing
    JSON/text file path (preflight existence).
    Returns a list of red rows in the block gaps shape; every row keeps
    gap_id "E-RECIPE-MISSING" (stable for existing consumers) and names
    a subcode (E-RECIPE-INVALID-STATEMENT / E-RECIPE-INVALID-LEMMA /
    E-RECIPE-INVALID-TACTIC / E-RECIPE-NUMERIC-PATH /
    E-RECIPE-DRIVER-MISSING) plus the profile.  Empty for every
    non-heavy task.  The caller refuses the order and dispatches no
    executable forge package.
    """
    profile, source = _recipe_profile(task_card)
    if profile is None:
        return []
    recipe = task_card.get("recipe")
    if not isinstance(recipe, dict) or not recipe:
        return [{
            "gap_id": RECIPE_GAP_ID,
            "kind": "design-recipe-missing",
            "subcode": RECIPE_GAP_ID,
            "profile": profile,
            "trigger": source,
            "reason": "heavy task order (heavy_class=%r, profile=%s via "
                      "%s) carries no recipe object; no recipe, no forge "
                      "(the N2 design-first law): required fields %s"
                      % (task_card.get("heavy_class"), profile, source,
                         "statement + driver/target_files"
                         if profile == "filter-only"
                         else ", ".join(RECIPE_FIELDS)),
        }]
    reds = []
    if profile == "filter-only":
        statement = recipe.get("statement")
        if not (isinstance(statement, str) and statement != ""):
            reds.append((RECIPE_SUB_STATEMENT,
                         "filter-only recipe needs statement (the target "
                         "module/certificate names)"))
        driver = recipe.get("driver")
        targets = recipe.get("target_files")
        if not _nonempty_recipe_list(driver) \
                and not _nonempty_recipe_list(targets):
            reds.append((RECIPE_SUB_DRIVER,
                         "filter-only recipe needs a non-empty driver or "
                         "target_files list"))
        sub, reason = _lemma_chain_problem(recipe.get("lemma_chain"),
                                           profile)
        if sub is not None:
            reds.append((sub, reason))
        sub, reason = _key_tactics_problem(recipe.get("key_tactics"),
                                           required=False)
        if sub is not None:
            reds.append((sub, reason))
    else:
        sub, reason = _statement_prop_form(recipe.get("statement"))
        if sub is not None:
            reds.append((RECIPE_SUB_STATEMENT, reason))
        sub, reason = _lemma_chain_problem(recipe.get("lemma_chain"),
                                           profile)
        if sub is not None:
            reds.append((sub, reason))
        sub, reason = _key_tactics_problem(recipe.get("key_tactics"),
                                           required=True)
        if sub is not None:
            reds.append((sub, reason))
    sub, reason = _numeric_check_problem(recipe.get("numeric_check"))
    if sub is not None:
        reds.append((sub, reason))
    return [{
        "gap_id": RECIPE_GAP_ID,
        "kind": "design-recipe-missing",
        "subcode": sub,
        "profile": profile,
        "trigger": source,
        "reason": "heavy task order recipe (%s profile via %s) is "
                  "invalid: %s" % (profile, source, reason)
    } for sub, reason in reds]


def intake(task_card, index_path=None, ledger_path=None, top_n=6,
           allow_empty=False):
    """Assemble the zeroth-step block + channel + ledger row (the slot contract).

    Returns {"zeroth_step_block": ..., "channel": ..., "ledger_row_id": ...}.
    Raises IntakeUsageError (rc2 family) on a bad card and on an
    unconfigured index (no --index / env var), IntakeIndexEmptyError
    (rc7 family) on a configured index that cannot serve unless
    allow_empty is passed, and IntakeLedgerError (rc9 family) when the
    ledger leg refuses.
    """
    _validate_card(task_card)
    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
        raise IntakeUsageError("top_n must be an int >= 1, got %r" % (top_n,))
    if not isinstance(allow_empty, bool):
        raise IntakeUsageError("allow_empty must be a boolean, got %r"
                               % (allow_empty,))
    index_path = resolve_index(index_path)
    if index_path is None:
        raise IntakeUsageError(
            "no corpus index configured: pass --index or set %s (there is "
            "no built-in default; the machine-pinned absolute default was "
            "removed at fullrepair-20261213)" % ENV_INDEX)
    records, routing, index_ref, gap = load_index(index_path)
    if gap is not None and not allow_empty:
        raise IntakeIndexEmptyError(
            "corpus index unusable (%s): %s; pass --allow-empty (CLI) or "
            "allow_empty=true (run/HOOK context) to emit the SKIP-GAP "
            "artifact explicitly" % (gap["kind"], gap["reason"]), gap=gap)
    text = task_text(task_card)
    tokens = task_tokens(text)
    artifact_types = (task_card.get("artifact_types")
                      or list(FAMILY_LETTERS))

    block = {
        "block_version": BLOCK_VERSION,
        "slot": SLOT,
        "status": "GREEN" if gap is None else "SKIP-GAP",
        "index_ref": index_ref,
        "gate_1_skills": build_skills_gate(records, routing, text, tokens),
        "gate_2_cards": [_record_entry(record, verdict)
                         for record, verdict in ranked(records, text, tokens)
                         if record.get("category") == "card"][:top_n],
        "gate_3_docs": {
            "named_paths": list(task_card.get("read_paths") or []),
            "corpus_docs": [_record_entry(record, verdict)
                            for record, verdict in
                            ranked(records, text, tokens)
                            if record.get("category") in DOC_CATEGORIES][:top_n],
        },
        "gate_4_constraints": build_constraints_gate(records, artifact_types),
        "declaration_template": DECLARATION_TEMPLATE,
        "gaps": [],
    }
    if gap is not None:
        block["gaps"].append(gap)
    block["gaps"].append({
        "gap_id": FAMILY_GAP_ID,
        "kind": "family-mapping-provenance",
        "reason": FAMILY_PROVENANCE_NOTE,
    })
    # mount B B-1 (wave RW-UPG8-20261225): the mechanical recipe gate.
    # A heavy order without its design recipe refuses the order here,
    # BEFORE the ledger row lands (a refusal cannot poison the route
    # record - the same ordering the empty-index fault fixed at
    # fullrepair-20261213) and before any executable forge package is
    # dispatched.  Non-heavy tasks skip the gate entirely (the reds
    # list is empty and nothing else in the intake path changes).
    recipe_reds = check_design_recipe(task_card, block)
    if recipe_reds:
        block["gaps"].extend(recipe_reds)
        block["status"] = "REFUSED"
        raise IntakeUsageError(
            "%s: %s (status REFUSED; no ledger row written, no forge "
            "package dispatched)" % (RECIPE_GAP_ID, recipe_reds[0]["reason"]))
    channel = build_channel(task_card, text)

    route = channel["mode"] + (SKIP_ROUTE_SUFFIX if gap is not None else "")
    budget = task_card.get("budget")
    if budget is None:
        budget = task_ledger.BUDGET_UNSPECIFIED
    ts_kind = task_card.get("ts_kind") or "runtime-utc"
    rc, message, row_id = task_ledger.append_row(
        task_card["task_id"], task_card["goal"], route, budget, ts_kind,
        ledger_path=ledger_path)
    if rc == task_ledger.RC_LEDGER:
        raise IntakeLedgerError(
            "task_ledger refused the row for task_id %r: %s"
            % (task_card["task_id"], message))
    return {"zeroth_step_block": block, "channel": channel,
            "ledger_row_id": row_id}


def run(context):
    """Script-plugin protocol adapter (rwf-plugins/1, sibling registry.py).

    context is a JSON-able dict: {"task_card": {...}} required, optional
    {"index", "ledger", "top", "allow_empty"}.  Returns the new stage
    context: the input context extended with the intake result fields
    (zeroth_step_block / channel / ledger_row_id).  Raises IntakeUsageError
    on a bad context (the registry reports it as the loud PL-R red naming
    this plugin and the slot), IntakeIndexEmptyError (rc7 family) on an
    unusable index unless allow_empty is set, and IntakeLedgerError when
    the ledger leg refuses (rc9 family).
    """
    if not isinstance(context, dict):
        raise IntakeUsageError("run(context) requires a JSON-able dict "
                               "context, got %s" % type(context).__name__)
    known = ("task_card", "index", "ledger", "top", "allow_empty")
    unknown = sorted(k for k in context if k not in known)
    if unknown:
        raise IntakeUsageError(
            "unknown run(context) key(s) %s (strict shape: the contract "
            "fixes the key set %s)" % (", ".join(unknown), ", ".join(known)))
    task_card = context.get("task_card")
    if not isinstance(task_card, dict):
        raise IntakeUsageError(
            "run(context).task_card must be a JSON object, got %r"
            % (task_card,))
    top = context.get("top")
    if top is None:
        top = 6
    result = intake(task_card, index_path=context.get("index"),
                    ledger_path=context.get("ledger"), top_n=top,
                    allow_empty=bool(context.get("allow_empty")))
    merged = dict(context)
    merged.update(result)
    return merged


def HOOK(ctx):
    """Runner hook protocol (engine/rwf_run.py _run_hooks contract).

    Never raises: a red verdict is a value the engine turns into its
    RW-C7-HOOK-RED red line.  Two shapes:

    - the runner's before_intake stage-8a ctx (engine/rwf_run.py:1056-1070)
      carries no task card yet -- the hook is the honest no-op there
      (the builtin intake-note precedent: "nothing to do"), so the dual
      protocol door resolves callable-HOOK instead of dying at
      RW-E-HOOK-SHAPE;
    - a ctx carrying {"task_card": {...}} (a driver that stages the card
      into the hook) gets the real intake: verdict ok with the block
      status + row id, red on an unusable index (rc7 family) unless
      ctx["allow_empty"], red on a bad card (rc2 family note), red when
      the ledger leg refuses (rc9 family note).
    """
    if not isinstance(ctx, dict):
        return {"verdict": "red",
                "note": "HOOK requires a dict ctx, got %s"
                        % type(ctx).__name__}
    card = ctx.get("task_card")
    if card is None:
        return {"verdict": "ok",
                "note": "before_intake: no task_card in ctx; intake "
                        "deferred to the engine intake face (hook door "
                        "no-op)"}
    top = ctx.get("top")
    if top is None:
        top = 6
    try:
        result = intake(card, index_path=ctx.get("index"),
                        ledger_path=ctx.get("ledger"), top_n=top,
                        allow_empty=bool(ctx.get("allow_empty")))
    except IntakeIndexEmptyError as exc:
        return {"verdict": "red",
                "note": "task_intake empty-index (rc7): %s" % exc}
    except IntakeUsageError as exc:
        return {"verdict": "red", "note": "task_intake usage (rc2): %s" % exc}
    except IntakeLedgerError as exc:
        return {"verdict": "red",
                "note": "task_intake ledger (rc9): %s" % exc}
    block = result["zeroth_step_block"]
    note = "task_intake %s task_id=%s ledger_row_id=%s" % (
        block["status"], card.get("task_id"), result["ledger_row_id"])
    if block["status"] != "GREEN":
        note = "BELL " + note
    return {"verdict": "ok", "note": note}


def _cmd_intake(args):
    try:
        with open(args.task_card, "r", encoding="utf-8") as handle:
            card = json.load(handle)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        sys.stderr.write("FAULT task_intake: task card unreadable or not "
                         "valid UTF-8 JSON at %s: %s\n" % (args.task_card, exc))
        return RC_USAGE
    try:
        result = intake(card, index_path=args.index, ledger_path=args.ledger,
                        top_n=args.top, allow_empty=args.allow_empty)
    except IntakeUsageError as exc:
        sys.stderr.write("FAULT task_intake: %s\n" % exc)
        return RC_USAGE
    except IntakeIndexEmptyError as exc:
        sys.stderr.write("FAULT task_intake: %s\n" % exc)
        return RC_EMPTY
    except IntakeLedgerError as exc:
        sys.stderr.write("FAULT task_intake: %s\n" % exc)
        return RC_LEDGER
    # Locale-proof canonical stdout: ensure_ascii=True keeps the emitted
    # bytes identical on every console codepage (the CJK record data rides
    # as \uXXXX escapes; consumers decode the JSON, not the console).
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    block = result["zeroth_step_block"]
    if block["status"] != "GREEN":
        # Bell line (fullrepair-20261213): the explicit --allow-empty path is
        # loud -- the BELL line names the skip before the summary line.
        reason = (block["gaps"][0]["reason"] if block["gaps"]
                  else "index unusable")
        print("BELL intake status=%s :: %s" % (block["status"], reason))
    print("INTAKE %s task_id=%s ledger_row_id=%s"
          % (block["status"], card.get("task_id"), result["ledger_row_id"]))
    return RC_OK


def _fixture_index():
    """Deterministic mini corpus for the selftest (fixture, not the real one)."""
    def rec(rid, category, title, keywords, symptoms, skills=(), summary=""):
        return {"id": rid, "category": category, "rel_path": "rel/%s" % rid,
                "abs_path": "D:/fixture/%s.md" % rid,
                "source_path": "D:/fixture/%s.md#L1-L2" % rid,
                "title": title, "md5": "f" * 32, "keywords": list(keywords),
                "symptoms": list(symptoms), "skills": list(skills),
                "mcp_tools": [], "summary": summary}

    def con(rid, title, keywords, symptoms, summary=""):
        return rec(rid, "constraint", title, keywords, symptoms,
                   summary=summary)

    documents = [
        rec("FIX-SKILL-CI", "skill", "ci sop", ("ci",),
            ("ci redline",), skills=("cw-ci-sop",),
            summary="ci certification flow"),
        rec("FIX-CARD-1", "card", "acceptance full set",
            ("\u9a8c\u6536", "\u622a\u65ad\u89c6\u56fe"),
            ("\u9a8c\u6536\u8bfb\u6570\u53d6\u81ea\u5168\u91cf\u96c6\u5408",),
            summary="read the full set, not a truncation view"),
        rec("FIX-DOC-1", "doc", "readme contract",
            ("readme",), ("readme is the contract",),
            summary="readme is the openness contract"),
        rec("FIX-PROC-1", "process", "slow compile",
            ("\u7f16\u8bd1\u592a\u6162",), ("\u7f16\u8bd1\u592a\u6162",),
            summary="compile slow"),
        con("FIX-C01", "constraint 1 zero axiom",
            ("Axiom", ".v\u9762", "Admitted"), ("print assumptions not closed",)),
        con("FIX-C02", "constraint 2 carrier",
            ("\u8f7d\u4f53\u9762", "\u8bed\u53e5\u9762"), ("real carrier",)),
        con("FIX-C03", "constraint 3 reals",
            ("Reals", "\u8f7d\u4f53"), ("stdlib reals",)),
        con("FIX-C04", "constraint 4 prop",
            ("Prop", "\u8bed\u53e5\u9762"), ("prop leak",)),
        con("FIX-C05", "constraint 5 header",
            ("\u5934\u6ce8", "\u82f1\u6587", "\u53f6"),
            ("five field header",)),
        con("FIX-C06", "constraint 6 assumption",
            ("\u516c\u7406", "Admitted"), ("temporary axiom",)),
        con("FIX-C07", "constraint 7 roster",
            ("\u540d\u518c", "kernel"), ("roster skip",)),
        con("FIX-C08", "constraint 8 language",
            ("\u8bed\u8a00\u95f8", "CJK", "\u4ea7\u51fa\u6587\u672c"),
            ("cjk in output",)),
    ]
    routing = [{"scenario": "ci scenario", "symptoms": ["ci redline"],
                "skills": ["cw-ci-sop"], "mcp_tools": [],
                "guidance": "", "source": "fixture"}]
    return {"schema": "cw.techdoc-vault-index/2.1", "vault": "fixture",
            "built_at": "2026-12-12 00:00:00", "documents": documents,
            "mcp_routing": routing, "total_docs": len(documents)}


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def run_selftest():
    """Run the selftest vectors; rc0 iff every vector passes."""
    import shutil
    import tempfile
    results = []
    tmp = tempfile.mkdtemp(prefix="task_intake_selftest_")
    try:
        # v00 path-law v0.6(3): no machine-pinned default index exists; the
        # resolution order is --index > env > None (unconfigured = usage
        # fault naming the env var).  Environment-free check.
        saved_env = os.environ.pop(ENV_INDEX, None)
        try:
            unconfigured = resolve_index(None)
            ok00 = (unconfigured is None
                    and ENV_INDEX == "ROCWASH_TASK_INTAKE_INDEX"
                    and "DEFAULT_INDEX" not in globals())
        finally:
            if saved_env is not None:
                os.environ[ENV_INDEX] = saved_env
        results.append(_report("v00", "no machine-pinned default index",
                               ok00,
                               "resolve_index(None)=None (env unset); "
                               "DEFAULT_INDEX removed",
                               [str(unconfigured), ENV_INDEX]))

        fixture_path = os.path.join(tmp, "fixture_index.json")
        with open(fixture_path, "w", encoding="utf-8") as handle:
            json.dump(_fixture_index(), handle, ensure_ascii=False)
        card = {
            "task_id": "intake-demo-1",
            "goal": "ci redline check: \u9a8c\u6536\u8bfb\u6570\u53d6\u81ea"
                    "\u5168\u91cf\u96c6\u5408, \u7f16\u8bd1\u592a\u6162",
            "symptoms": ["acceptance reads a truncation view"],
            "keywords": ["\u9a8c\u6536"],
            "artifact_types": ["A", "C"],
            "read_paths": ["D:/fixture/README.md"],
            "budget": 45,
            "channel_hints": ["probe"],
        }
        ledger1 = os.path.join(tmp, "ledger1.jsonl")
        result = intake(card, index_path=fixture_path, ledger_path=ledger1)
        block = result["zeroth_step_block"]

        # v01 happy path: block GREEN, gates populated, ledger row landed.
        led1 = os.path.exists(ledger1)
        ok01 = (block["status"] == "GREEN"
                and block["index_ref"]["records_loaded"] == 12
                and len(block["gate_2_cards"]) == 1
                and block["gate_2_cards"][0]["id"] == "FIX-CARD-1"
                and block["gate_3_docs"]["named_paths"] ==
                ["D:/fixture/README.md"]
                and any(s["skill"] == "cw-ci-sop"
                        for s in block["gate_1_skills"]["skills"])
                and block["gate_1_skills"]["note"] == SKILLS_FALLBACK_NOTE
                and len(block["gate_4_constraints"]["families"]["A"]["atoms"]) > 0
                and result["channel"]["mode"] == "workflow"
                and len(result["channel"]["exceptions"]) == 6
                and result["ledger_row_id"] == "intake-demo-1"
                and led1)
        results.append(_report("v01", "happy intake end-to-end", ok01,
                               "GREEN block, gates populated, ledger row",
                               [block["status"],
                                str(len(block["gate_2_cards"])),
                                str(len(result["channel"]["exceptions"])),
                                result["ledger_row_id"]]))

        # v02 empty-index fault (fullrepair-20261213): a configured but
        # absent index refuses loud (rc7 family) BEFORE any ledger row
        # lands -- the refusal cannot poison the route record.
        absent_path = os.path.join(tmp, "absent.json")
        ledger2 = os.path.join(tmp, "ledger2.jsonl")
        try:
            intake(card, index_path=absent_path, ledger_path=ledger2)
            fault2, msg2 = False, "no fault raised"
        except IntakeIndexEmptyError as exc:
            fault2 = (exc.rc == RC_EMPTY
                      and "--allow-empty" in str(exc)
                      and "allow_empty" in str(exc))
            msg2 = str(exc)
        results.append(_report(
            "v02", "absent index -> rc7 empty-index fault, no ledger row",
            fault2 and not os.path.exists(ledger2),
            "IntakeIndexEmptyError rc=7 naming the flag; ledger untouched",
            [msg2, "ledger_exists=%s" % os.path.exists(ledger2)]))

        # v02b the sanctioned green path: allow_empty=True emits the
        # SKIP-GAP value + GAP row + ledger row with the GAP route suffix.
        result2 = intake(card, index_path=absent_path, ledger_path=ledger2,
                         allow_empty=True)
        block2 = result2["zeroth_step_block"]
        rows2 = __import__("task_ledger").read_ledger(ledger2)
        ok02b = (block2["status"] == "SKIP-GAP"
                 and block2["gaps"][0]["gap_id"] == INDEX_GAP_ID
                 and block2["gaps"][0]["kind"] == "index-missing"
                 and result2["channel"]["mode"] == "workflow"
                 and block2["index_ref"] is None
                 and len(rows2) == 1
                 and rows2[0]["route"].endswith(SKIP_ROUTE_SUFFIX))
        results.append(_report("v02b", "allow_empty -> SKIP-GAP + GAP row + "
                               "route suffix", ok02b,
                               "SKIP-GAP + GAP-[ROUND3]-INTAKE-INDEX + "
                               "route suffix",
                               [block2["status"],
                                block2["gaps"][0]["kind"],
                                rows2[0]["route"] if rows2 else "no-row"]))

        # v03 corrupt index bytes: the refusal names the parse reason; the
        # explicit flag still yields the SKIP-GAP value (never silent).
        corrupt = os.path.join(tmp, "corrupt.json")
        with open(corrupt, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        try:
            intake(card, index_path=corrupt,
                   ledger_path=os.path.join(tmp, "ledger3.jsonl"))
            fault3 = "no fault raised"
        except IntakeIndexEmptyError as exc:
            fault3 = str(exc)
        result3 = intake(card, index_path=corrupt,
                         ledger_path=os.path.join(tmp, "ledger3.jsonl"),
                         allow_empty=True)
        kind3 = result3["zeroth_step_block"]["gaps"][0]["kind"]
        results.append(_report(
            "v03", "corrupt index -> rc7 refusal, then SKIP-GAP behind "
            "the flag",
            "index-unreadable" in fault3
            and kind3 == "index-unreadable"
            and result3["zeroth_step_block"]["status"] == "SKIP-GAP",
            "index-unreadable on both paths",
            [fault3[:80], kind3]))

        # v03b unconfigured index (no --index, env unset): usage fault
        # (rc2 family) naming the env var (path-law v0.6(3) form).
        saved_env = os.environ.pop(ENV_INDEX, None)
        try:
            try:
                intake(card, index_path=None,
                       ledger_path=os.path.join(tmp, "ledger3b.jsonl"))
                fault3b, msg3b = False, "no fault raised"
            except IntakeUsageError as exc:
                fault3b, msg3b = True, str(exc)
        finally:
            if saved_env is not None:
                os.environ[ENV_INDEX] = saved_env
        results.append(_report(
            "v03b", "unconfigured index -> usage fault naming the env var",
            fault3b and ENV_INDEX in msg3b
            and not os.path.exists(os.path.join(tmp, "ledger3b.jsonl")),
            "IntakeUsageError naming ROCWASH_TASK_INTAKE_INDEX",
            [msg3b]))

        # v04 card shape faults, each named at its field.
        faults = []
        for tag, bad in (
                ("task_id", {"goal": "g"}),
                ("task_id-cjk", {"task_id": "\u4efb\u52a1", "goal": "g"}),
                ("goal", {"task_id": "ok-1"}),
                ("unknown-key", {"task_id": "ok-1", "goal": "g",
                                 "wavelength": 1}),
                ("artifact_types", {"task_id": "ok-1", "goal": "g",
                                    "artifact_types": ["D"]}),
                ("budget", {"task_id": "ok-1", "goal": "g", "budget": 0}),
                ("ts_kind", {"task_id": "ok-1", "goal": "g",
                             "ts_kind": "Bad Kind"}),
                ("symptoms", {"task_id": "ok-1", "goal": "g",
                              "symptoms": ["", 3]}),
        ):
            try:
                intake(bad, index_path=fixture_path,
                       ledger_path=os.path.join(tmp, "ledger4.jsonl"))
                faults.append("%s:no-fault" % tag)
            except IntakeUsageError as exc:
                faults.append("%s:fault" % tag)
        results.append(_report("v04", "card shape faults named",
                               all(f.endswith(":fault") for f in faults)
                               and len(faults) == 8,
                               "8/8 IntakeUsageError", faults))

        # v05 determinism: same inputs -> byte-identical canonical JSON.
        # The volatile screen targets the PLUGIN-AUTHORED scaffold strings
        # (the notes/templates/criteria that could ride a replayable ask
        # template, the rwf_spec R2 discipline); verbatim index-data
        # passthrough fields (built_at/record ids/paths, emitted only under
        # *_verbatim or data names) are exempt by the engine journal
        # semantics: recorded results replay, they are not baked templates.
        ledger5a = os.path.join(tmp, "ledger5a.jsonl")
        ledger5b = os.path.join(tmp, "ledger5b.jsonl")
        ra = intake(card, index_path=fixture_path, ledger_path=ledger5a)
        rb = intake(card, index_path=fixture_path, ledger_path=ledger5b)
        same = (canonical_json(ra) == canonical_json(rb))
        scaffold = "\n".join(
            [SKILLS_FALLBACK_NOTE, DECLARATION_TEMPLATE, CHANNEL_BASIS,
             CHANNEL_NOTE, FAMILY_PROVENANCE_NOTE, SKIP_ROUTE_SUFFIX,
             FAMILY_LABELS["A"], FAMILY_LABELS["B"], FAMILY_LABELS["C"]]
            + [c["criterion"] + " " + c["source_ref"]
               for c in SIX_EXCEPTION_CHECKS])
        volatile_hits = []
        for rx in VOLATILE_RES:
            volatile_hits.extend(rx.findall(scaffold))
        results.append(_report(
            "v05", "deterministic block + scaffold free of volatile values",
            same and not volatile_hits,
            "byte-identical; scaffold has no timestamp/run-id/counter",
            ["same=%s" % same, "volatile=%d" % len(volatile_hits)]))

        # v06 idempotent replay: second intake on the same ledger appends
        # nothing and returns the settled row id (exp_port contract).
        ledger6 = os.path.join(tmp, "ledger6.jsonl")
        r6a = intake(card, index_path=fixture_path, ledger_path=ledger6)
        r6b = intake(card, index_path=fixture_path, ledger_path=ledger6)
        rows6 = __import__("task_ledger").read_ledger(ledger6)
        results.append(_report(
            "v06", "settled intake replay appends nothing",
            r6a["ledger_row_id"] == r6b["ledger_row_id"]
            and len(rows6) == 1,
            "same row id, one ledger row",
            [r6a["ledger_row_id"], r6b["ledger_row_id"], str(len(rows6))]))

        # v07 family coverage: every constraint atom binds >= 1 family;
        # fixture spot checks A={01..07}, B={07}, C={05,08}.
        cons = [d for d in _fixture_index()["documents"]
                if d["category"] == "constraint"]
        assign = {c["id"]: family_of(c) for c in cons}
        fam_a = sorted(k for k, v in assign.items() if "A" in v)
        fam_b = sorted(k for k, v in assign.items() if "B" in v)
        fam_c = sorted(k for k, v in assign.items() if "C" in v)
        coverage_ok = all(len(v) >= 1 for v in assign.values()) \
            and fam_a == ["FIX-C0%d" % i for i in range(1, 8)] \
            and fam_b == ["FIX-C07"] and fam_c == ["FIX-C05", "FIX-C08"]
        results.append(_report(
            "v07", "family rules coverage (fixture)",
            coverage_ok and not block["gate_4_constraints"]["unassigned_ids"],
            "A={C01..C07}, B={C07}, C={C05,C08}, none unassigned",
            ["A=%s" % ",".join(fam_a), "B=%s" % ",".join(fam_b),
             "C=%s" % ",".join(fam_c)]))

        # v08 engine registration form: a wave spec carrying this file as a
        # plugins.before_intake script-path entry validates green under the
        # engine face (rwf_spec); a ghost path trips PH-C7-PLUGIN-ENTRY.
        engine_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, engine_dir)
        import rwf_spec
        here = os.path.abspath(__file__)
        spec_ok = {
            "wave": {"id": "reg-check", "version": "1.0.0", "budget": 5,
                     "carrier": "builtin.std"},
            "shared": None,
            "phases": [{"name": "P", "seats": [{"name": "s1",
                        "ask_template": "Do the intake."}],
                        "gates": [], "join": "all"}],
            "plugins": {"before_intake": [here], "after_route": [],
                        "ask_transform": [], "receipt_adjudicator": [],
                        "feedback_sink": []},
            "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                    "domain": "reg-check"},
            "holes": [],
        }
        reds_ok = rwf_spec.validate_spec(spec_ok)
        spec_ghost = json.loads(json.dumps(spec_ok))
        spec_ghost["plugins"]["before_intake"] = [os.path.join(tmp, "ghost.py")]
        reds_ghost = rwf_spec.validate_spec(spec_ghost)
        ghost_hit = any(r.code == "PH-C7-PLUGIN-ENTRY" for r in reds_ghost)
        results.append(_report(
            "v08", "engine registration form (before_intake script path)",
            not reds_ok and ghost_hit,
            "spec green with this file, PH-C7-PLUGIN-ENTRY on ghost",
            [r.line() for r in reds_ok]
            + [r.line() for r in reds_ghost]))

        # v09 six-exception matching: probe hint -> EXC-5 matched; EXC-6
        # can never match (GAP-[ROUND3]).
        exc = {c["id"]: c for c in result["channel"]["exceptions"]}
        results.append(_report(
            "v09", "exception checks matching + EXC-6 GAP",
            exc["EXC-5"]["matched"] is True
            and exc["EXC-5"]["matched_on"] == ["probe"]
            and exc["EXC-6"]["matched"] is False
            and "GAP-[ROUND3]" in exc["EXC-6"]["criterion"]
            and exc["EXC-1"]["matched"] is False,
            "EXC-5 matched on probe, EXC-6 never, EXC-1 silent",
            ["%s=%s" % (k, v["matched"]) for k, v in sorted(exc.items())]))

        # v10 SKIP-GAP path still emits the six checks and skills note
        # (channel and block scaffolds are index-independent by design).
        ok10 = (len(result2["channel"]["exceptions"]) == 6
                and result2["zeroth_step_block"]["gate_1_skills"]["note"]
                == SKILLS_FALLBACK_NOTE
                and "skills_get" in
                result2["zeroth_step_block"]["gate_1_skills"]["note"]
                and result2["zeroth_step_block"]["declaration_template"]
                == DECLARATION_TEMPLATE)
        results.append(_report(
            "v10", "SKIP-GAP block keeps scaffolds + fallback note", ok10,
            "6 checks, skills_get note, declaration template",
            [str(len(result2["channel"]["exceptions"]))]))

        # v11 real-index smoke (environment-gated): with the round-3 corpus
        # configured (env ROCWASH_TASK_INTAKE_INDEX) and present, the real
        # intake must be GREEN and family coverage must hold over the 8
        # real constraint atoms; reported SKIP when unconfigured/absent.
        real_index = resolve_index(None)
        if real_index and os.path.isfile(real_index):
            ledger11 = os.path.join(tmp, "ledger11.jsonl")
            r11 = intake(card, index_path=real_index, ledger_path=ledger11)
            b11 = r11["zeroth_step_block"]
            real_records, _rt, _ref, _gap = load_index(real_index)
            real_cons = [r for r in real_records
                         if r.get("category") == "constraint"]
            covered = all(family_of(c) for c in real_cons)
            c08 = [c for c in real_cons if c.get("id", "").endswith("08")]
            c08_in_c = bool(c08) and "C" in family_of(c08[0])
            ok11 = (b11["status"] == "GREEN"
                    and b11["index_ref"]["records_declared"] == 272
                    and covered and c08_in_c)
            results.append(_report(
                "v11", "real round-3 corpus intake", ok11,
                "GREEN, 272 declared, all constraints covered, C08 in C",
                [b11["status"],
                 str(b11["index_ref"]["records_loaded"]),
                 str(len(real_cons)), str(c08_in_c)]))
        else:
            results.append(_report(
                "v11", "real round-3 corpus intake",
                True, "SKIP: index unconfigured or absent on this machine",
                ["index not present: %s" % real_index]))

        # v12 artifact_types filter: requesting only C drops the A-only
        # atoms from the emitted sections (family filter honors the card).
        card_c = dict(card)
        card_c["artifact_types"] = ["C"]
        r12 = intake(card_c, index_path=fixture_path,
                     ledger_path=os.path.join(tmp, "ledger12.jsonl"))
        fams12 = r12["zeroth_step_block"]["gate_4_constraints"]["families"]
        ok12 = ("A" not in fams12 and "C" in fams12
                and len(fams12["C"]["atoms"]) >= 1)
        results.append(_report(
            "v12", "artifact_types family filter", ok12,
            "only the requested families emitted", [sorted(fams12)]))

        # v13 real registration: registry.json carries task_intake.py under
        # before_intake; running the stage in-process through the sibling
        # registry face executes this file's run() adapter (trace
        # source=script) and the ledger row lands (end-to-end slot proof).
        import registry as reg_mod
        root, _raw = reg_mod.load_registry(None)
        entries = root["slots"]["before_intake"]
        stage_ctx = {"task_card": card, "index": fixture_path,
                     "ledger": os.path.join(tmp, "ledger13.jsonl")}
        stage = reg_mod.run_stage("before_intake", stage_ctx)
        trace0 = stage.trace[0] if stage.trace else {}
        rows13 = task_ledger.read_ledger(os.path.join(tmp, "ledger13.jsonl"))
        ok13 = (entries == ["task_intake.py"]
                and stage.builtin is False
                and trace0.get("source") == "script"
                and isinstance(stage.context.get("zeroth_step_block"), dict)
                and stage.context.get("ledger_row_id") == "intake-demo-1"
                and len(rows13) == 1)
        results.append(_report(
            "v13", "registered under before_intake (registry run_stage)",
            ok13,
            "entries=[task_intake.py], trace source=script, block+row in ctx",
            [str(entries), str(trace0.get("source")),
             str(stage.context.get("ledger_row_id")), str(len(rows13))]))

        # v14 HOOK face (engine/rwf_run.py _run_hooks contract): the
        # runner's stage-8a ctx (no task card) is the honest no-op (ok);
        # a ctx carrying the card runs the real intake (ok, row lands);
        # an unusable index is a red verdict naming rc7 unless
        # allow_empty; a non-dict ctx is a red value.  Never raises.
        hook_a = HOOK({"engine_dir": "x"})
        ledger14 = os.path.join(tmp, "ledger14.jsonl")
        hook_b = HOOK({"task_card": card, "index": fixture_path,
                       "ledger": ledger14})
        hook_c = HOOK({"task_card": card, "index": absent_path})
        hook_d = HOOK({"task_card": card, "index": absent_path,
                       "allow_empty": True})
        rows14 = task_ledger.read_ledger(ledger14)
        hook_e = HOOK(None)
        ok14 = (hook_a["verdict"] == "ok"
                and "no task_card" in hook_a["note"]
                and hook_b["verdict"] == "ok"
                and "GREEN" in hook_b["note"]
                and len(rows14) == 1
                and hook_c["verdict"] == "red"
                and "rc7" in hook_c["note"]
                and hook_d["verdict"] == "ok"
                and hook_d["note"].startswith("BELL ")
                and "SKIP-GAP" in hook_d["note"]
                and hook_e["verdict"] == "red")
        results.append(_report(
            "v14", "HOOK face: stage-8a no-op, green, rc7 red, BELL ok",
            ok14,
            "ok(no task_card), ok+row, red rc7, ok BELL SKIP-GAP, "
            "non-dict->red",
            [str(hook_a), str(hook_b), str(hook_c), str(hook_d),
             str(hook_e)]))

        # v15 dual protocol door: loaded exactly the way the runner loads
        # a script plugin (importlib from the file path), the module must
        # expose BOTH callable doors -- run (registry protocol) and HOOK
        # (runner hook door, engine/rwf_run.py:501 getattr).  Before
        # fullrepair-20261213 this file died at RW-E-HOOK-SHAPE through
        # the hook door.
        import importlib.util
        spec15 = importlib.util.spec_from_file_location(
            "task_intake_dualprobe", os.path.abspath(__file__))
        mod15 = importlib.util.module_from_spec(spec15)
        spec15.loader.exec_module(mod15)
        doors = [name for name in ("run", "HOOK")
                 if callable(getattr(mod15, name, None))]
        ok15 = doors == ["run", "HOOK"]
        results.append(_report(
            "v15", "dual protocol doors (run + HOOK)", ok15,
            "both getattr doors callable (runner HOOK shape)",
            [str(doors)]))

        # v16 the mount-B B-1 recipe gate: a heavy order (heavy_class
        # leafify-split) with no recipe refuses with E-RECIPE-MISSING
        # BEFORE any ledger row lands (the refusal cannot poison the
        # route record); a recipe-complete heavy order passes end to
        # end; the legacy non-heavy card is untouched (zero reds).
        heavy_card = dict(card)
        heavy_card["task_id"] = "intake-heavy-1"
        heavy_card["heavy_class"] = "leafify-split"
        ledger16a = os.path.join(tmp, "ledger16a.jsonl")
        try:
            intake(heavy_card, index_path=fixture_path,
                   ledger_path=ledger16a)
            fault16, msg16 = False, "no fault raised"
        except IntakeUsageError as exc:
            fault16 = ("E-RECIPE-MISSING" in str(exc)
                       and "no recipe" in str(exc))
            msg16 = str(exc)
        rows16a = task_ledger.read_ledger(ledger16a) \
            if os.path.exists(ledger16a) else []
        reds16 = check_design_recipe(heavy_card, {})
        ok16 = (fault16 and not rows16a and len(reds16) == 1
                and reds16[0]["gap_id"] == RECIPE_GAP_ID)
        results.append(_report(
            "v16", "heavy order without recipe refused (E-RECIPE-MISSING, "
            "no ledger row)", ok16,
            "usage fault naming E-RECIPE-MISSING; 0 ledger rows; 1 red row",
            [str(fault16), msg16[:120], str(len(rows16a)),
             str(len(reds16))]))

        # v17 a recipe-complete heavy order passes; an incomplete recipe
        # (empty key_tactics) still refuses naming the field.
        heavy_ok = dict(heavy_card)
        heavy_ok["recipe"] = {
            "statement": "forall x, P x -> Q x",
            "lemma_chain": ["P_iff_R", "R_to_Q"],
            "key_tactics": ["intro", "rewrite P_iff_R", "apply R_to_Q"],
            "numeric_check": "not-applicable",
        }
        r17 = intake(heavy_ok, index_path=fixture_path,
                     ledger_path=os.path.join(tmp, "ledger17.jsonl"))
        heavy_partial = dict(heavy_card)
        heavy_partial["task_id"] = "intake-heavy-2"
        heavy_partial["recipe"] = {"statement": "S",
                                   "lemma_chain": ["L"],
                                   "key_tactics": ""}
        reds17 = check_design_recipe(heavy_partial, {})
        ok17 = (r17["zeroth_step_block"]["status"] == "GREEN"
                and len(reds17) == 1
                and "key_tactics" in reds17[0]["reason"])
        results.append(_report(
            "v17", "recipe-complete heavy order passes; empty key_tactics "
            "red names the field", ok17,
            "GREEN block; 1 E-RECIPE-MISSING red naming key_tactics",
            [r17["zeroth_step_block"]["status"],
             reds17[0]["reason"][:120]]))

        # v18 the N4 stage-tag trigger form and the non-heavy zero-change
        # form: an N4-tagged goal without heavy_class is heavy; the
        # legacy card (no heavy_class, no N4 tag, no recipe) still
        # passes intake untouched.
        n4_card = dict(card)
        n4_card["task_id"] = "intake-n4-1"
        n4_card["goal"] = "forge leaf at stage N4 without a recipe"
        reds18a = check_design_recipe(n4_card, {})
        legacy_reds = check_design_recipe(card, {})
        r18 = intake(card, index_path=fixture_path,
                     ledger_path=os.path.join(tmp, "ledger18.jsonl"))
        ok18 = (len(reds18a) == 1
                and reds18a[0]["gap_id"] == RECIPE_GAP_ID
                and legacy_reds == []
                and r18["zeroth_step_block"]["status"] == "GREEN")
        results.append(_report(
            "v18", "N4 stage-tag triggers the gate; non-heavy legacy card "
            "unchanged", ok18,
            "1 red for the N4 tag; 0 reds and GREEN for the legacy card",
            [str(len(reds18a)), r18["zeroth_step_block"]["status"],
             str(legacy_reds)]))

        # v19 the third trigger form: a card with no heavy_class and no
        # N4 tag whose route_decision names a managed token still hits
        # the gate; a filter-only order with the reduced recipe passes
        # intake (lemma_chain exempt via the not-applicable note).
        route_card = dict(card)
        route_card["task_id"] = "intake-route-1"
        route_card["route_decision"] = "ExtractFilterA"
        reds19a = check_design_recipe(route_card, {})
        filter_card = dict(route_card)
        filter_card["recipe"] = {
            "statement": "certificate filter targets: mod_a, mod_b",
            "driver": "filter-driver-a",
            "lemma_chain": "not-applicable: certificate filter",
        }
        r19 = intake(filter_card, index_path=fixture_path,
                     ledger_path=os.path.join(tmp, "ledger19.jsonl"))
        reds19b = check_design_recipe(filter_card, {})
        ok19 = (len(reds19a) == 1 and reds19a[0]["gap_id"] == RECIPE_GAP_ID
                and reds19a[0]["profile"] == "filter-only"
                and reds19a[0]["trigger"] == "route_decision"
                and reds19b == []
                and r19["zeroth_step_block"]["status"] == "GREEN")
        results.append(_report(
            "v19", "managed route_decision triggers the gate; the "
            "filter-only reduced recipe passes", ok19,
            "1 E-RECIPE-MISSING (filter-only via route_decision) without "
            "a recipe; GREEN with the reduced recipe",
            [str(len(reds19a)),
             reds19a[0]["reason"][:100] if reds19a else "(none)",
             r19["zeroth_step_block"]["status"], str(reds19b)]))

        # v20 the subcodes: a full-set recipe with a fabricated tactic
        # name lands E-RECIPE-INVALID-TACTIC, a malformed lemma name
        # lands E-RECIPE-INVALID-LEMMA (gap_id stays E-RECIPE-MISSING).
        bad_tactic = dict(heavy_ok)
        bad_tactic["task_id"] = "intake-badtac-1"
        bad_tactic["recipe"] = dict(heavy_ok["recipe"])
        bad_tactic["recipe"]["key_tactics"] = ["nonexistent_tactic_xyz"]
        reds20a = check_design_recipe(bad_tactic, {})
        bad_lemma = dict(heavy_ok)
        bad_lemma["task_id"] = "intake-badlemma-1"
        bad_lemma["recipe"] = dict(heavy_ok["recipe"])
        bad_lemma["recipe"]["lemma_chain"] = ["has space", "ok_name"]
        reds20b = check_design_recipe(bad_lemma, {})
        tactic_text = dict(heavy_ok)
        tactic_text["task_id"] = "intake-tactictext-1"
        tactic_text["recipe"] = dict(heavy_ok["recipe"])
        tactic_text["recipe"]["statement"] = "intros. rewrite. reflexivity."
        reds20c = check_design_recipe(tactic_text, {})
        ok20 = (len(reds20a) == 1
                and reds20a[0]["subcode"] == RECIPE_SUB_TACTIC
                and reds20a[0]["gap_id"] == RECIPE_GAP_ID
                and len(reds20b) == 1
                and reds20b[0]["subcode"] == RECIPE_SUB_LEMMA
                and len(reds20c) == 1
                and reds20c[0]["subcode"] == RECIPE_SUB_STATEMENT
                and "tactic" in reds20c[0]["reason"])
        results.append(_report(
            "v20", "fabricated tactic / malformed lemma / tactic-text "
            "statement each refuse with their subcode", ok20,
            "E-RECIPE-INVALID-TACTIC, E-RECIPE-INVALID-LEMMA, "
            "E-RECIPE-INVALID-STATEMENT under gap_id E-RECIPE-MISSING",
            [reds20a[0]["subcode"], reds20b[0]["subcode"],
             reds20c[0]["subcode"]]))

        # v21 the numeric_check preflight: an existing JSON path passes,
        # a missing path refuses naming it, the not-applicable note
        # passes.
        numeric_path = os.path.join(tmp, "fraction_check.json")
        with open(numeric_path, "w", encoding="utf-8", newline="\n") as h:
            h.write("{}\n")
        ok_num = dict(heavy_ok)
        ok_num["task_id"] = "intake-numok-1"
        ok_num["recipe"] = dict(heavy_ok["recipe"])
        ok_num["recipe"]["numeric_check"] = numeric_path
        reds21a = check_design_recipe(ok_num, {})
        bad_num = dict(ok_num)
        bad_num["recipe"] = dict(ok_num["recipe"])
        bad_num["recipe"]["numeric_check"] = os.path.join(tmp,
                                                          "missing.json")
        reds21b = check_design_recipe(bad_num, {})
        ok21 = (reds21a == []
                and len(reds21b) == 1
                and reds21b[0]["subcode"] == RECIPE_SUB_NUMERIC
                and "missing.json" in reds21b[0]["reason"])
        results.append(_report(
            "v21", "numeric_check preflight existence (existing path "
            "passes, missing path refuses, note passes)", ok21,
            "0 reds on the real path; 1 E-RECIPE-NUMERIC-PATH on the "
            "missing path",
            [str(reds21a), reds21b[0]["reason"][:100] if reds21b
             else "(none)"]))

        # v22 the explicit recipe_profile: it overrides the derived
        # profile (an N4-tagged order the dispatcher profiles as
        # filter-only takes the reduced set), an unknown profile value
        # is a card usage fault, and the prescription spelling triggers
        # like route_decision.
        explicit_card = dict(card)
        explicit_card["task_id"] = "intake-explicit-1"
        explicit_card["goal"] = "strip prints at stage N4"
        explicit_card["recipe_profile"] = "filter-only"
        explicit_card["recipe"] = {
            "statement": "print-strip targets: mod_c",
            "driver": "strip-driver",
        }
        r22 = intake(explicit_card, index_path=fixture_path,
                     ledger_path=os.path.join(tmp, "ledger22.jsonl"))
        presc_card = dict(card)
        presc_card["task_id"] = "intake-presc-1"
        presc_card["prescription"] = "LeafifySplit"
        reds22b = check_design_recipe(presc_card, {})
        profile22 = _recipe_profile(presc_card)
        try:
            _validate_card(dict(card, recipe_profile="not-a-profile"))
            fault22 = False
        except IntakeUsageError:
            fault22 = True
        ok22 = (r22["zeroth_step_block"]["status"] == "GREEN"
                and profile22 == ("leafify-split", "prescription")
                and len(reds22b) == 1
                and reds22b[0]["profile"] == "leafify-split"
                and fault22)
        results.append(_report(
            "v22", "explicit recipe_profile wins; unknown profile is a "
            "usage fault; prescription spells the same trigger", ok22,
            "GREEN on the profiled filter-only N4 card; leafify-split "
            "via prescription; usage fault on the unknown profile",
            [r22["zeroth_step_block"]["status"], str(profile22),
             reds22b[0]["profile"] if reds22b else "(none)",
             str(fault22)]))
        sys.modules.pop("task_intake_dualprobe", None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_OK if passed == total else RC_USAGE


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="coordination-native before_intake plugin: zeroth-step "
                    "four-gate block + channel proposal + task_ledger row "
                    "(zero LLM, pure index lookup + assembly)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_intake = sub.add_parser("intake", help="intake one JSON task card")
    p_intake.add_argument("task_card", help="path to the task card JSON file")
    p_intake.add_argument("--index", default=None,
                          help="unified corpus index (default: env %s; "
                               "unset env with no flag is a usage fault "
                               "naming it)" % ENV_INDEX)
    p_intake.add_argument("--allow-empty", action="store_true",
                          help="explicitly allow the SKIP-GAP artifact when "
                               "the index cannot serve (default is the rc-7 "
                               "empty-index fault; the green path prints a "
                               "BELL line)")
    p_intake.add_argument("--ledger", default=None,
                          help="task ledger JSONL (default: the task_ledger "
                               "face default, <cwd>/docs/task-ledger.jsonl)")
    p_intake.add_argument("--top", type=int, default=6,
                          help="match cap per gate (default 6)")
    p_intake.set_defaults(func=_cmd_intake)
    p_selftest = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector passes")
    p_selftest.set_defaults(func=lambda _a: run_selftest())
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
