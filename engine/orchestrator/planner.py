#!/usr/bin/env python3
# -*- coding: ascii -*-
"""planner.py (v01) - the orchestration planner face (decision tier T2).

Purpose.  Implements the merged decision volume's plan tier T2 ("lookup
first + bounded planner + sedimentation", derivations/decision.json
"plan_tier"): a covered task class is served by an index lookup that casts
a plan out of the matched routing atoms; an uncovered task class gets a
schema-bound planner draft, one GAP-[PLAN]-[n] registration row (the HP1
human review point), and the sedimentation contract (a successful close
promotes exactly one new routing atom into the sediment stream).  A
planner red (schema red or atom-reference red) closes the GAP row red and
refuses the request per the T1 behavior -- the T2 failure branch is never
weaker than T1.  Pure stdlib, zero network, no engine-tree writes outside
engine/orchestrator/.

The two self-validation gates of a plan (decision.json
sedimentation.planner_contract.self_validation_gates)
--------------------------------
    gate 1  the plan bytes are validated by the engine validator face as
            a subprocess: [sys.executable, "-I", <rwf_spec.py>,
            "validate", <plan.json>] with expect_rc 0 (canonical argv
            form adjudicated ADJ-X1 in ADJUDICATION-orchestration.md:
            the "validate" subcommand with a positional spec argument;
            the "--spec" flag form was rejected by the code read).
    gate 2  the atom-reference checker (this file, subcommand
            "check-atoms"): every phase of the plan cites at least one
            routing atom id, and every cited id resolves in the lookup
            surface.  The lookup surface is the served index routing
            records UNION the sediment stream (decision.json
            sedimentation.lookup_surface; a promotion takes effect
            immediately, so a sediment atom is citable the moment it
            lands).  A phase citing zero atoms is red unless the plan
            carries a registered GAP row id -- the gap-born draft is the
            T2 growth path, not a failure; a plan citing an id that
            resolves nowhere is always red (refusal per T1).

Citation convention (this face's binding rule)
----------------------------------------------
A phase "cites" an atom id when the id appears as a token in the phase's
serialized form (its name, its seats' ask templates, or its gates' argv
elements).  The checker scans the canonical JSON of the phase for each
known id; no hidden side channel exists.

Mechanical coverage rule (this face's binding rule, revisable by the
registry owner; honest registration, not corpus law)
--------------------------------
A task card is COVERED iff at least one lookup-surface atom matches it:
  - an atom symptom equals a card symptom (case-folded, whitespace
    collapsed), or
  - at least two of the atom's keywords equal card keywords or card text
    tokens (case-folded).
Otherwise the class is UNCOVERED and takes the gap path.  The matched
atoms, their scores and the rule version are recorded in the derivation
volume, so the coverage decision is auditable, never silent.

Plan shape (rwf-wave/1, strict)
--------------------------------
The emitted plan is a valid rwf-wave/1 document (rwf_spec.py docstring
contract): wave / shared / phases / plugins / prm / holes, argv-array
gates, ask templates free of volatile values (the R2 screen).  This face
bakes NO volatile value into any template: no timestamp, no run id, no
round counter -- loop state rides step_id naming at the driver (decision
ADJ-C20).  Plugins slots are emitted empty: the driver binds the engine
faces itself, and the engine-side registration is the registry owner's
volume, not the plan's.

Artifacts (all under engine/orchestrator/, the write scope)
--------------------------------
    plans/<plan-id>.plan.json                    the plan (gate 1 subject)
    derivations/derivation-plan-<plan-id>.md     criteria volume (decision
                                                 planner_contract
                                                 derivation_face; rows are
                                                 mechanical reads of
                                                 decision.json criteria_lines
                                                 plus the matched atoms)
    gaps/GAP-PLAN-registry.jsonl                 append-only GAP-[PLAN]-[n]
                                                 registry (HP1 rows; a red
                                                 close is recorded, history
                                                 is never rewritten)
    sediment/routing-sediment.jsonl              the sediment stream (six
                                                 content keys: scenario /
                                                 symptoms / skills /
                                                 mcp_tools / guidance, plus
                                                 id and status:"sediment";
                                                 decision.json
                                                 sedimentation.artifact)

Determinism: same (card bytes, index bytes, sediment bytes, registry
bytes) yield byte-identical artifacts.  No clock, no run id, no counter
enters any artifact; GAP numbering and sediment numbering are derived
from the current registry/stream bytes alone.  Filenames are ASCII (the
plan id is sanitized to ^[a-z0-9][a-z0-9._-]*$).

Exit codes
----------
    0  plan issued (covered GREEN plan, or gap-born schema-bound draft
       with its GAP-[PLAN]-[n] row registered)
    1  plan red: every red line printed in the engine two-form signature;
       the GAP row (when one was opened for this attempt) is closed red
       and the request is refused per T1
    2  tool-side fault ("FAULT ..." on stderr: unreadable card/index,
       bad usage; never a plan red)

Commands
--------
    python -I planner.py plan --task-card CARD.json [--out DIR]
                              [--index PATH] [--sediment PATH]
                              [--gaps PATH] [--derivations DIR]
    python -I planner.py check-atoms --plan PLAN.json [--index PATH]
                                     [--sediment PATH]
    python -I planner.py selftest
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

FACE = "planner"
PLANNER_VERSION = "1.0.0"
RC_OK = 0
RC_RED = 1
RC_FAULT = 2

COVERAGE_RULE = "planner-coverage/1"
ATOMS_PER_PHASE_MIN = 1
DEFAULT_BUDGET = 60

ORCHESTRATOR_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.path.dirname(ORCHESTRATOR_DIR)
RWF_SPEC_PATH = os.path.join(ENGINE_DIR, "rwf_spec.py")

PLAN_DIR = os.path.join(ORCHESTRATOR_DIR, "plans")
DERIVATION_DIR = os.path.join(ORCHESTRATOR_DIR, "derivations")
GAPS_PATH = os.path.join(ORCHESTRATOR_DIR, "gaps", "GAP-PLAN-registry.jsonl")
SEDIMENT_PATH = os.path.join(ORCHESTRATOR_DIR, "sediment",
                             "routing-sediment.jsonl")

# No built-in default index path (path-law v0.6(3): the machine-pinned
# absolute default was a hosted-environment landmine, the skill_query
# 90fac64 incident class, removed at fullrepair-20261213).  Resolution is
# --index > env > none; an unconfigured index is a usage fault (rc 2)
# naming the env var, never a machine pin.
ENV_INDEX = "ROCWASH_PLANNER_INDEX"

PLAN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
WAVE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")

GAP_ROW_KEYS = ("gap_id", "task_id", "goal", "reason", "status",
                "human_review_point", "match_report", "contract")
SEDIMENT_CONTENT_KEYS = ("scenario", "symptoms", "skills", "mcp_tools",
                         "guidance")

# The volatile screen (rwf_spec.py R2, lexical and conservative) mirrored
# here so the planner can self-screen templates before the validator ever
# sees them; the validator remains the authority.
_VOLATILE_RES = (
    re.compile(r"\b20\d{6}\b"),
    re.compile(r"\b20\d{2}-\d{2}-\d{2}\b"),
    re.compile(r"\bdwfrun-[0-9a-f]{6,}\b"),
    re.compile(r"\brun[# ]?\d{4,}\b"),
    re.compile(r"\b(round|attempt|iter|rev)[ -]?\d+\b", re.IGNORECASE),
)


class PlannerFault(Exception):
    """Tool-side fault; never masquerades as a plan red."""

    def __init__(self, code, field, human):
        Exception.__init__(self, human)
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "FAULT %s field=%s :: %s" % (self.code, self.field, self.human)


class PlannerRed(Exception):
    """Plan reds; carries Red rows in the engine two-form signature."""

    def __init__(self, reds):
        Exception.__init__(self, "\n".join(r.line() for r in reds))
        self.reds = list(reds)


class Red(object):
    """One red line: RED <code> field=<dotted-path> :: <human form>."""

    __slots__ = ("code", "field", "human")

    def __init__(self, code, field, human):
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "RED %s field=%s :: %s" % (self.code, self.field, self.human)


# --------------------------------------------------------------------------
# small shared helpers
# --------------------------------------------------------------------------

def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def _clip(text, limit=72):
    text = " ".join(str(text).split())
    if len(text) > limit:
        return text[:limit] + "..."
    return text


def _norm_token(text):
    return " ".join(str(text).split()).casefold()


def sanitize_plan_id(raw):
    """Lowercase an ASCII plan/wave id to the rwf-wave/1 id grammar.

    Non-conforming characters fold to '.'; a non-conforming first
    character is prefixed 'p'.  The mapping is deterministic and
    collision-bounded by the task card's own task_id uniqueness."""
    text = str(raw).strip().casefold()
    text = re.sub(r"[^a-z0-9._-]+", ".", text)
    text = text.strip(".")
    if not text:
        text = "plan"
    if not re.match(r"^[a-z0-9]", text):
        text = "p" + text
    return text[:64]


def validate_card(card):
    """Task card shape (intake-compatible subset; strict keys)."""
    if not isinstance(card, dict):
        raise PlannerFault("PL-C7-CARD-NOTOBJ", "task_card",
                           "task_card must be a JSON object, got %s"
                           % type(card).__name__)
    known = ("task_id", "goal", "symptoms", "keywords", "text",
             "artifact_types", "read_paths", "budget", "ts_kind",
             "channel_hints")
    unknown = sorted(k for k in card if k not in known)
    if unknown:
        raise PlannerFault(
            "PL-C7-CARD-KEY", "task_card",
            "unknown task_card key(s) %s; the planner card contract fixes "
            "the key set %s" % (", ".join(unknown), ", ".join(known)))
    for key in ("task_id", "goal"):
        value = card.get(key)
        if not isinstance(value, str) or not value:
            raise PlannerFault("PL-C7-CARD-KEY", "task_card.%s"
                               % key, "task_card.%s must be a non-empty "
                               "string" % key)
    if card.get("task_id") and not card["task_id"].isascii():
        raise PlannerFault("PL-C7-CARD-ASCII", "task_card.task_id",
                           "task_card.task_id must be ASCII (engine "
                           "discipline: ASCII filenames derive from it)")
    for key in ("symptoms", "keywords", "read_paths", "channel_hints"):
        value = card.get(key)
        if value is not None and (not isinstance(value, list)
                                  or any(not isinstance(v, str) or not v
                                         for v in value)):
            raise PlannerFault(
                "PL-C7-CARD-KEY", "task_card.%s" % key,
                "task_card.%s must be a list of non-empty strings" % key)


def load_card(path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise PlannerFault("PL-C7-CARD-UNREADABLE", "task_card",
                           "task card unreadable: %s" % exc)
    try:
        card = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise PlannerFault("PL-C7-CARD-UNREADABLE", "task_card",
                           "task card is not valid UTF-8 JSON: %s" % exc)
    validate_card(card)
    return card


# --------------------------------------------------------------------------
# lookup surface: served index routing records UNION the sediment stream
# --------------------------------------------------------------------------

def resolve_index_path(path=None):
    """The documented index resolution chain as a pure path question:
    explicit --index path > ROCWASH_PLANNER_INDEX env > None (no load, no
    fault).  Single source shared by load_index and the loop-gate argv
    emission face (build_plan), so the two resolution faces cannot
    drift."""
    return path or os.environ.get(ENV_INDEX)


def load_index(path=None):
    """Load the corpus index; returns (records, index_ref).

    Absent or unreadable index is a fault, not a silent skip: the planner
    cannot claim a lookup it did not run.  An unconfigured index (no
    --index and no env var) is likewise a usage fault naming
    ROCWASH_PLANNER_INDEX: the machine-pinned absolute default was
    removed at fullrepair-20261213 (path-law v0.6(3))."""
    path = resolve_index_path(path)
    if not path:
        raise PlannerFault(
            "PL-C7-INDEX-UNCONFIGURED", "index",
            "no corpus index configured: pass --index or set %s (there is "
            "no built-in default; the machine-pinned absolute default was "
            "removed at fullrepair-20261213)" % ENV_INDEX)
    try:
        with open(path, "r", encoding="utf-8") as handle:
            index = json.load(handle)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise PlannerFault("PL-C7-INDEX-UNREADABLE", "index",
                           "index unreadable or not JSON (%s): %s"
                           % (path, exc))
    records = index.get("documents")
    if not isinstance(records, list):
        raise PlannerFault("PL-C7-INDEX-SHAPE", "index.documents",
                           "index.documents must be a list")
    return records, path


def load_sediment(path=None):
    """Load the sediment stream; returns (rows, path).  Absent file is the
    honest empty stream (the stream starts empty), an unreadable present
    file is a fault."""
    path = path or SEDIMENT_PATH
    if not os.path.exists(path):
        return [], path
    rows = []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, 1):
                text = line.strip()
                if not text:
                    continue
                row = json.loads(text)
                if not isinstance(row, dict):
                    raise PlannerFault(
                        "PL-C7-SEDIMENT-ROW", "sediment.line=%d" % lineno,
                        "sediment row %d is not a JSON object" % lineno)
                rows.append(row)
    except OSError as exc:
        raise PlannerFault("PL-C7-SEDIMENT-UNREADABLE", "sediment",
                           "sediment stream unreadable: %s" % exc)
    except ValueError as exc:
        raise PlannerFault("PL-C7-SEDIMENT-ROW", "sediment",
                           "sediment stream is not JSONL: %s" % exc)
    return rows, path


def lookup_surface(index_path=None, sediment_path=None):
    """The routing-atom lookup surface: index routing-category records
    UNION sediment rows.  Returns a list of normalized atom dicts with
    keys: id, origin ("index"|"sediment"), symptoms, keywords, skills,
    mcp_tools, guidance."""
    records, index_path = load_index(index_path)
    rows, sediment_path = load_sediment(sediment_path)
    atoms = []
    for record in records:
        if record.get("category") != "routing":
            continue
        atoms.append({
            "id": record.get("id"),
            "origin": "index",
            "symptoms": [s for s in record.get("symptoms", [])
                         if isinstance(s, str) and s],
            "keywords": [k for k in record.get("keywords", [])
                         if isinstance(k, str) and k],
            "skills": [s for s in record.get("skills", [])
                       if isinstance(s, str) and s],
            "mcp_tools": [t for t in record.get("mcp_tools", [])
                          if isinstance(t, str) and t],
            "guidance": record.get("summary", ""),
            "title": record.get("title", ""),
        })
    for row in rows:
        if row.get("status") != "sediment":
            continue
        atoms.append({
            "id": row.get("id"),
            "origin": "sediment",
            "symptoms": [s for s in row.get("symptoms", [])
                         if isinstance(s, str) and s],
            "keywords": [],
            "skills": [s for s in row.get("skills", [])
                       if isinstance(s, str) and s],
            "mcp_tools": [t for t in row.get("mcp_tools", [])
                          if isinstance(t, str) and t],
            "guidance": row.get("guidance", ""),
            "title": row.get("scenario", ""),
        })
    return atoms


# --------------------------------------------------------------------------
# mechanical coverage rule
# --------------------------------------------------------------------------

def match_atoms(card, atoms):
    """Score every atom against the card; returns (matches, covered).

    A match entry: {"id", "origin", "score", "symptom_hits", "keyword_hits"}.
    Covered iff the best atom has at least one exact symptom hit, or at
    least two exact keyword hits (the rule documented in the module
    docstring, version COVERAGE_RULE)."""
    card_symptoms = set(_norm_token(s)
                        for s in (card.get("symptoms") or []))
    card_keywords = set(_norm_token(k)
                        for k in (card.get("keywords") or []))
    text_tokens = set(_norm_token(card.get("text") or "").split())
    matches = []
    for atom in atoms:
        atom_symptoms = set(_norm_token(s) for s in atom["symptoms"])
        symptom_hits = sorted(card_symptoms & atom_symptoms)
        atom_keywords = set(_norm_token(k) for k in atom["keywords"])
        keyword_hits = sorted((card_keywords | text_tokens)
                              & atom_keywords)
        score = 3 * len(symptom_hits) + len(keyword_hits)
        if score > 0:
            matches.append({"id": atom["id"], "origin": atom["origin"],
                            "score": score,
                            "symptom_hits": symptom_hits,
                            "keyword_hits": keyword_hits})
    matches.sort(key=lambda m: (-m["score"], str(m["id"])))
    covered = bool(matches) and matches[0]["score"] >= 3 \
        or bool(matches) and len(matches[0]["keyword_hits"]) >= 2
    return matches, covered


# --------------------------------------------------------------------------
# plan casting
# --------------------------------------------------------------------------

def _screen_volatile(text, field, reds):
    for pattern in _VOLATILE_RES:
        hit = pattern.search(text)
        if hit:
            reds.append(Red(
                "PL-C9-VOLATILE", field,
                "template carries a volatile-value hit %r (the R2 screen "
                "mirrored from rwf_spec.py); loop state rides step_id "
                "naming at the driver, never baked bytes" % hit.group(0)))


def build_plan(card, matches, atoms, gap_row, plan_id=None,
               plan_path=None, gaps_path=None, sediment_path=None,
               index_path=None):
    """Cast the plan dict (rwf-wave/1 strict) out of the matched atoms.

    gap_row is None for a covered plan, or the registered GAP row dict for
    a gap-born draft.  plan_path is the final on-disk plan location (the
    runtime atom-check gate argv pins it).  index_path is the caller's
    --index (None = resolve through the env chain); its resolution result
    rides the emitted loop-gate argv as --index <abs path> so the gate
    subprocess is standalone-complete.  Returns (plan, reds)."""
    reds = []
    plan_id = plan_id or sanitize_plan_id(card["task_id"])
    if not PLAN_ID_RE.match(plan_id):
        reds.append(Red("PL-E-PLAN-ID", "wave.id",
                        "plan id %r violates the wave id grammar" % plan_id))
    matched_ids = [m["id"] for m in matches if m["id"]]
    budget = card.get("budget")
    if budget is None or budget == "unspecified":
        budget = DEFAULT_BUDGET

    if gap_row is not None:
        cite_line = ("Class not covered by the lookup surface; gap-born "
                     "draft %s (HP1 human review point pending). Success "
                     "promotes one sediment atom (sedimentation contract)."
                     % gap_row["gap_id"])
        provenance = gap_row["gap_id"]
    else:
        cite_line = ("Covered class; routing atoms %s. Execute the task "
                     "per the atom guidance and the zeroth-step block "
                     "carried on the seat packet."
                     % ", ".join(matched_ids) if matched_ids else "")
        provenance = ",".join(matched_ids)

    template = (
        "Orchestrated seat for plan %s (%s). Class provenance: %s. "
        "Write the typed receipt {\"seat\", \"state\", \"evidence\"} as "
        "one JSON packet into the spool top level {{spool.path}}; states "
        "PASS|FAIL|SKIPPED-honest; never fabricate a receipt."
        % (plan_id, COVERAGE_RULE, provenance))
    _screen_volatile(template, "phases[0].seats[0].ask_template", reds)
    atom_check_cmd = [
        sys.executable or "python", "-I", os.path.abspath(__file__),
        "check-atoms", "--plan", plan_path,
    ]
    # E6 deferred residual, closed at fullrepair-20261213 (R3 seat): the
    # loop-gate argv is standalone-complete.  The index resolution result
    # (--index > env > none, the load_index chain verbatim) is appended
    # as --index <abs path> -- abs like the planner-face pin above, so a
    # gate replay from any cwd resolves.  With no index configured at
    # emission the argv stays exactly as before (the gate then leans on
    # the env chain and fails PL-C7-INDEX-UNCONFIGURED honestly).
    resolved_index = resolve_index_path(index_path)
    if resolved_index:
        atom_check_cmd += ["--index", os.path.abspath(resolved_index)]
    if gaps_path is not None:
        atom_check_cmd += ["--gaps", gaps_path]
    if sediment_path is not None:
        atom_check_cmd += ["--sediment", sediment_path]
    plan = {
        "wave": {"id": plan_id, "version": "1.0.0", "budget": budget,
                 "carrier": "dry_run"},
        "shared": None,
        "phases": [
            {"name": "route-and-execute",
             "join": "seq",
             "seats": [{"name": "%s-seat" % plan_id,
                        "ask_template": template,
                        "result_schema_ref": "typed-receipt/1"}],
             "gates": [{"name": "atom-reference-check",
                        "cmd": atom_check_cmd,
                        "expect_rc": 0,
                        "capture_stderr": True}]},
        ],
        "plugins": {"before_intake": [], "after_route": [],
                    "ask_transform": [], "receipt_adjudicator": [],
                    "feedback_sink": []},
        "prm": {"enabled": True, "rubric_ver": "R-PRM-1.3",
                "domain": "planner-%s" % plan_id},
        "holes": [],
    }
    if gap_row is not None:
        plan["holes"] = [{"name": "gap-%s" % gap_row["gap_id"].lower(),
                          "type": "gap-registration"}]
    return plan, reds


# --------------------------------------------------------------------------
# atom-reference checker (self-validation gate 2)
# --------------------------------------------------------------------------

def _id_boundary_pattern(token):
    """Word-boundary form for one atom id: delimited by anything that is
    not [A-Za-z0-9-]; the id's own interior hyphens are part of the
    escaped literal, and a trailing punctuation dot never glues on."""
    return (r"(?<![A-Za-z0-9-])" + re.escape(str(token))
            + r"(?![A-Za-z0-9-])")


def check_atom_refs(plan, atoms, gap_ids=()):
    """Every phase cites >= 1 known atom id; every cited id resolves.

    gap_ids: the set of registered GAP row ids that sanction an
    atom-less phase (the gap-born draft path).  Returns (reds, cites)
    where cites maps phase name -> sorted cited id list."""
    known = set(str(a["id"]) for a in atoms if a.get("id"))
    gap_ids = set(gap_ids)
    reds = []
    cites = {}
    for p_index, phase in enumerate(plan.get("phases") or []):
        field = "phases[%d]" % p_index
        serialized = _canon(phase)
        found = sorted(tok for tok in known
                       if re.search(_id_boundary_pattern(tok), serialized))
        cites[phase.get("name", str(p_index))] = found
        gap_hit = sorted(g for g in gap_ids
                         if re.search(_id_boundary_pattern(g), serialized))
        if len(found) < ATOMS_PER_PHASE_MIN:
            if gap_hit:
                # sanctioned gap-born draft: honest, not a red
                continue
            reds.append(Red(
                "PL-E-ATOM-UNCOVERED", field + ".atoms",
                "phase cites %d atom id(s); every phase must cite >= %d "
                "atom id(s) present in the lookup surface, or carry a "
                "registered GAP row id (gap-born draft path)"
                % (len(found), ATOMS_PER_PHASE_MIN)))
    # a cited-but-unknown id cannot exist by construction here (found ids
    # come from the known set), so the unknown-cite red is carried by the
    # driver-side strict check below.
    return reds, cites


def check_cited_ids_known(plan, atoms):
    """Strict form used by the driver: every RT-/x3-/SED- shaped token in
    a phase must resolve in the lookup surface.  Returns reds."""
    known = set(str(a["id"]) for a in atoms if a.get("id"))
    token_re = re.compile(
        r"(?<![A-Za-z0-9-])((?:RT|x3|SED)-[A-Za-z0-9](?:[-A-Za-z0-9]*"
        r"[A-Za-z0-9])?)(?![A-Za-z0-9-])")
    reds = []
    for p_index, phase in enumerate(plan.get("phases") or []):
        serialized = _canon(phase)
        for token in sorted(set(token_re.findall(serialized))):
            if token not in known:
                reds.append(Red(
                    "PL-E-ATOM-UNKNOWN", "phases[%d]" % p_index,
                    "phase cites atom id %r which resolves nowhere in "
                    "the lookup surface (index routing records UNION "
                    "sediment stream)" % token))
    return reds


# --------------------------------------------------------------------------
# GAP-[PLAN]-[n] registry (append-only; HP1 human review point)
# --------------------------------------------------------------------------

def _registry_rows(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            text = line.strip()
            if not text:
                continue
            try:
                row = json.loads(text)
            except ValueError as exc:
                raise PlannerFault("PL-C7-GAP-ROW", "gaps.line=%d" % lineno,
                                   "gap registry row %d is not JSON: %s"
                                   % (lineno, exc))
            if not isinstance(row, dict) \
                    or not isinstance(row.get("gap_id"), str):
                raise PlannerFault(
                    "PL-C7-GAP-ROW", "gaps.line=%d" % lineno,
                    "gap registry row %d carries no gap_id string" % lineno)
            rows.append(row)
    return rows


def _next_gap_number(rows):
    top = 0
    for row in rows:
        match = re.match(r"^GAP-PLAN-(\d+)$", str(row.get("gap_id", "")))
        if match:
            top = max(top, int(match.group(1)))
    return top + 1


def _append_jsonl(path, row):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, ensure_ascii=True, sort_keys=True)
                     + "\n")


def register_gap(card, matches, gaps_path=None):
    """Open one GAP-[PLAN]-[n] row (HP1); returns the row dict.

    Numbering derives from the registry bytes alone (no clock, no
    counter state outside the file)."""
    gaps_path = gaps_path or GAPS_PATH
    rows = _registry_rows(gaps_path)
    number = _next_gap_number(rows)
    row = {
        "gap_id": "GAP-PLAN-%d" % number,
        "task_id": card["task_id"],
        "goal": card["goal"],
        "reason": "task class not covered by the lookup surface "
                  "(coverage rule %s: zero exact symptom hits, fewer "
                  "than two exact keyword hits on every atom)"
                  % COVERAGE_RULE,
        "status": "open",
        "human_review_point": "HP1",
        "match_report": matches,
        "contract": "a green close of the gap-born draft promotes exactly "
                    "one routing atom into the sediment stream "
                    "(routing-sediment.jsonl); the canonical rebuild "
                    "(HP2) audits promotions",
    }
    _append_jsonl(gaps_path, row)
    return row


def close_gap_red(gap_row, reds, gaps_path=None):
    """Close a GAP row red by appending a status row (append-only: the
    original open row is history, never rewritten)."""
    gaps_path = gaps_path or GAPS_PATH
    closure = dict(gap_row)
    closure["status"] = "closed-red"
    closure["close_reason"] = "planner red: %s" % "; ".join(
        r.line() for r in reds)[:400]
    _append_jsonl(gaps_path, closure)
    return closure


# --------------------------------------------------------------------------
# plan issuance (both self-validation gates) + derivation volume
# --------------------------------------------------------------------------

def write_plan(plan, out_dir=None):
    out_dir = out_dir or PLAN_DIR
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "%s.plan.json" % plan["wave"]["id"])
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(plan, ensure_ascii=False, indent=1) + "\n")
    return path


def gate1_spec_validate(plan_path):
    """Gate 1: the engine validator face as a subprocess (canonical argv
    form: validate <spec.json>, positional argument; ADJ-X1)."""
    cmd = [sys.executable or "python", "-I", RWF_SPEC_PATH, "validate",
           plan_path]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    return {
        "cmd": cmd,
        "rc": proc.returncode,
        "stdout": proc.stdout.decode("utf-8", "replace"),
        "stderr": proc.stderr.decode("utf-8", "replace"),
    }


def gate2_atom_refs(plan_path, index_path=None, sediment_path=None,
                    gaps_path=None):
    """Gate 2: atom-reference check on the plan bytes on disk."""
    try:
        with open(plan_path, "r", encoding="utf-8") as handle:
            plan = json.load(handle)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return [Red("PL-C7-PLAN-UNREADABLE", "plan",
                    "plan file unreadable or not JSON: %s" % exc)], {}
    atoms = lookup_surface(index_path, sediment_path)
    gap_ids = [row["gap_id"] for row in
               _registry_rows(gaps_path or GAPS_PATH)
               if isinstance(row.get("gap_id"), str)]
    reds, cites = check_atom_refs(plan, atoms, gap_ids=gap_ids)
    reds.extend(check_cited_ids_known(plan, atoms))
    return reds, cites


def derivation_text(plan, plan_path, card, matches, cites, gap_row,
                    gate1):
    """The derivation face: a mechanical criteria volume (decision
    sedimentation.planner_contract.derivation_face).  Every line is a
    read of decision.json criteria rows, the matched atoms, or the gate
    outputs -- no prose invention."""
    lines = []
    lines.append("# derivation-plan-%s -- planner criteria volume" %
                 plan["wave"]["id"])
    lines.append("")
    lines.append("- face: planner.py v%s (decision tier T2)" %
                 PLANNER_VERSION)
    lines.append("- plan: `%s`" % plan_path)
    lines.append("- coverage rule: %s (mechanical; documented in the "
                 "planner module docstring)" % COVERAGE_RULE)
    lines.append("- class: %s" % (
        "gap-born draft (%s)" % gap_row["gap_id"] if gap_row is not None
        else "covered"))
    lines.append("")
    lines.append("## Criteria rows (decision.json criteria_lines, "
                 "verbatim ids and rules)")
    lines.append("")
    lines.append("| id | rule | verdict |")
    lines.append("|----|------|---------|")
    decision_path = os.path.join(DERIVATION_DIR, "decision.json")
    criteria = []
    if os.path.exists(decision_path):
        try:
            with open(decision_path, "r", encoding="utf-8") as handle:
                criteria = json.load(handle).get("criteria_lines", [])
        except (OSError, ValueError):
            criteria = []
    for row in criteria:
        lines.append("| %s | %s | %s |" % (row.get("id", ""),
                                           _clip(row.get("rule", ""), 120),
                                           row.get("verdict", "")))
    if not criteria:
        lines.append("(decision.json not readable at derivation time; "
                     "no criteria rows were transcribed)")
    lines.append("")
    lines.append("## Matched atoms (mechanical coverage report)")
    lines.append("")
    if matches:
        lines.append("| id | origin | score | symptom hits | keyword "
                     "hits |")
        lines.append("|----|--------|-------|--------------|--------------|")
        for m in matches:
            lines.append("| %s | %s | %d | %s | %s |" % (
                m["id"], m["origin"], m["score"],
                "; ".join(m["symptom_hits"]) or "-",
                "; ".join(m["keyword_hits"]) or "-"))
    else:
        lines.append("None: the class took the GAP path (HP1).")
    lines.append("")
    lines.append("## Per-phase atom citations (gate 2 read-out)")
    lines.append("")
    for name, ids in cites.items():
        lines.append("- phase `%s`: %s" % (name, ", ".join(ids)
                                           if ids else "(no atom id; "
                                           "gap-born draft sanctioned by "
                                           "the registered GAP row)"
                                           if gap_row is not None
                                           else "(no atom id)"))
    lines.append("")
    lines.append("## Self-validation gates")
    lines.append("")
    lines.append("- gate 1 (rwf_spec validate, subprocess python -I): "
                 "rc=%d; argv=`%s`" % (gate1["rc"], " ".join(gate1["cmd"])))
    lines.append("- gate 2 (atom-reference checker, this face): see the "
                 "citation read-out above")
    lines.append("")
    lines.append("## Task card identity")
    lines.append("")
    lines.append("- task_id: %s" % card["task_id"])
    lines.append("- goal: %s" % _clip(card["goal"], 160))
    lines.append("- card symptoms: %s" % (
        ", ".join(card.get("symptoms") or []) or "-"))
    return "\n".join(lines) + "\n"


def issue_plan(card, out_dir=None, index_path=None, sediment_path=None,
               gaps_path=None, derivations_dir=None):
    """The full issuance path: coverage -> plan casting -> GAP row (when
    uncovered) -> gate 1 + gate 2 -> artifacts.

    Returns a dict: {status, plan, plan_path, plan_sha256, gap_row,
    matches, cites, gate1, gate2_reds}.  Raises PlannerRed on a plan red
    (the caller decides the T1 refusal bookkeeping), PlannerFault on
    tool faults."""
    validate_card(card)
    atoms = lookup_surface(index_path, sediment_path)
    matches, covered = match_atoms(card, atoms)
    gap_row = None
    if not covered:
        gap_row = register_gap(card, matches, gaps_path=gaps_path)
    plan_id = sanitize_plan_id(card["task_id"])
    out_dir = out_dir or PLAN_DIR
    plan_path = os.path.join(out_dir, "%s.plan.json" % plan_id)
    plan, reds = build_plan(card, matches, atoms, gap_row,
                            plan_path=plan_path, gaps_path=gaps_path,
                            sediment_path=sediment_path,
                            index_path=index_path)
    if reds:
        if gap_row is not None:
            close_gap_red(gap_row, reds, gaps_path=gaps_path)
        raise PlannerRed(reds)
    plan_path = write_plan(plan, out_dir=out_dir)
    gate1 = gate1_spec_validate(plan_path)
    if gate1["rc"] != 0:
        reds = [Red("PL-E-GATE1-SPEC", "plan.rwf_spec",
                    "gate 1 (rwf_spec validate) exited rc=%d; validator "
                    "output: %s" % (gate1["rc"],
                                    _clip(gate1["stdout"] + gate1["stderr"],
                                          200)))]
        if gap_row is not None:
            close_gap_red(gap_row, reds, gaps_path=gaps_path)
        raise PlannerRed(reds)
    gate2_reds, cites = gate2_atom_refs(
        plan_path, index_path=index_path, sediment_path=sediment_path,
        gaps_path=gaps_path)
    if gate2_reds:
        if gap_row is not None:
            close_gap_red(gap_row, gate2_reds, gaps_path=gaps_path)
        raise PlannerRed(gate2_reds)
    with open(plan_path, "rb") as handle:
        plan_sha = _sha256_hex(handle.read())
    derivations_dir = derivations_dir or DERIVATION_DIR
    if not os.path.isdir(derivations_dir):
        os.makedirs(derivations_dir, exist_ok=True)
    derivation_path = os.path.join(
        derivations_dir, "derivation-plan-%s.md" % plan["wave"]["id"])
    with open(derivation_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(derivation_text(plan, plan_path, card, matches, cites,
                                 gap_row, gate1))
    return {"status": "covered" if gap_row is None else "gap",
            "plan": plan, "plan_path": plan_path, "plan_sha256": plan_sha,
            "gap_row": gap_row, "matches": matches, "cites": cites,
            "gate1": gate1, "gate2_reds": gate2_reds}


# --------------------------------------------------------------------------
# sedimentation promotion (one success promotes exactly one atom)
# --------------------------------------------------------------------------

def promote(card, plan, plan_path, receipt_ref, skills, mcp_tools,
            sediment_path=None):
    """Cast one sediment routing atom (decision.json
    sedimentation.artifact).  The caller must have proven the trigger:
    green close + adjudicator acceptance + gap-born plan.  This function
    re-checks the plan is gap-shaped (carries a gap hole) and refuses
    otherwise: a covered class already owns its atom."""
    holes = plan.get("holes") or []
    if not any(str(h.get("name", "")).startswith("gap-") for h in holes):
        raise PlannerFault(
            "PL-C7-PROMOTE-NOTGAP", "plan.holes",
            "promotion refused: the plan carries no gap hole; a covered "
            "class already owns its routing atom and must not sediment a "
            "duplicate")
    sediment_path = sediment_path or SEDIMENT_PATH
    rows, _p = load_sediment(sediment_path)
    top = 0
    for row in rows:
        match = re.match(r"^SED-PLAN-(\d+)$", str(row.get("id", "")))
        if match:
            top = max(top, int(match.group(1)))
    atom = {
        "id": "SED-PLAN-%d" % (top + 1),
        "status": "sediment",
        "scenario": _clip(card["goal"], 120),
        "symptoms": list(card.get("symptoms") or []),
        "skills": sorted(set(skills)),
        "mcp_tools": sorted(set(mcp_tools)),
        "guidance": "promoted from plan %s (receipt %s); routing by the "
                    "symptom set above until the canonical rebuild folds "
                    "this row (HP2)" % (plan_path, receipt_ref),
    }
    for key in SEDIMENT_CONTENT_KEYS:
        if key not in atom:
            raise PlannerFault("PL-C7-PROMOTE-KEY", "atom.%s" % key,
                               "sediment atom missing content key %s" % key)
    _append_jsonl(sediment_path, atom)
    return atom


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _cmd_plan(args):
    try:
        card = load_card(args.task_card)
        result = issue_plan(card, out_dir=args.out, index_path=args.index,
                            sediment_path=args.sediment,
                            gaps_path=args.gaps,
                            derivations_dir=args.derivations)
    except PlannerRed as red:
        for item in red.reds:
            print(item.line())
        print("RED planner plan (%d red line(s)); request refused per T1"
              % len(red.reds))
        return RC_RED
    except PlannerFault as fault:
        sys.stderr.write(fault.line() + "\n")
        return RC_FAULT
    print(json.dumps({
        "status": result["status"],
        "plan_path": result["plan_path"],
        "plan_sha256": result["plan_sha256"],
        "gap_row": result["gap_row"],
        "matched_atoms": [m["id"] for m in result["matches"]],
        "gate1_rc": result["gate1"]["rc"],
        "cites": result["cites"],
    }, ensure_ascii=True, indent=1))
    print("GREEN planner plan (%s)" % result["status"])
    return RC_OK


def _cmd_check_atoms(args):
    try:
        reds, cites = gate2_atom_refs(args.plan, index_path=args.index,
                                      sediment_path=args.sediment,
                                      gaps_path=args.gaps)
    except PlannerFault as fault:
        sys.stderr.write(fault.line() + "\n")
        return RC_FAULT
    if reds:
        for item in reds:
            print(item.line())
        print("RED planner check-atoms (%d red line(s))" % len(reds))
        return RC_RED
    print(json.dumps({"cites": cites}, ensure_ascii=True))
    print("GREEN planner check-atoms")
    return RC_OK


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="orchestration planner face (decision tier T2; pure "
                    "stdlib; subprocess only for the rwf_spec gate)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_plan = sub.add_parser("plan", help="issue a plan for one task card")
    p_plan.add_argument("--task-card", required=True)
    p_plan.add_argument("--out", default=None,
                        help="plan output directory (default plans/)")
    p_plan.add_argument("--index", default=None,
                        help="corpus index path (default %s)" % ENV_INDEX)
    p_plan.add_argument("--sediment", default=None)
    p_plan.add_argument("--gaps", default=None)
    p_plan.add_argument("--derivations", default=None)
    p_plan.set_defaults(func=_cmd_plan)
    p_check = sub.add_parser("check-atoms",
                             help="atom-reference checker (gate 2)")
    p_check.add_argument("--plan", required=True)
    p_check.add_argument("--index", default=None)
    p_check.add_argument("--sediment", default=None)
    p_check.add_argument("--gaps", default=None)
    p_check.set_defaults(func=_cmd_check_atoms)
    p_selftest = sub.add_parser(
        "selftest", help="run the frozen vector battery; rc0 iff all pass")
    p_selftest.set_defaults(func=lambda _args: run_selftest())
    args = parser.parse_args(argv)
    return args.func(args)


# --------------------------------------------------------------------------
# selftest (temporary fixtures; the rwf_spec gate runs as a real
# subprocess exactly as production does)
# --------------------------------------------------------------------------

def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def run_selftest():
    import tempfile
    import shutil

    ok = True
    work = tempfile.mkdtemp(prefix="planner_selftest_")
    try:
        plans_dir = os.path.join(work, "plans")
        gaps_path = os.path.join(work, "gaps", "GAP-PLAN-registry.jsonl")
        sediment_path = os.path.join(work, "sediment",
                                     "routing-sediment.jsonl")
        deriv_dir = os.path.join(work, "derivations")

        # Fixture index (path-law v0.6(3): the selftest is environment-
        # free -- it never reads a machine-pinned corpus; the fixture
        # routing atom mirrors the real RT-05 symptom face).
        fixture_index_path = os.path.join(work, "fixture_index.json")
        with open(fixture_index_path, "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(json.dumps({
                "schema": "cw.techdoc-vault-index/2.1",
                "vault": "planner-fixture",
                "built_at": "2026-01-01 00:00:00",
                "total_docs": 1,
                "documents": [{
                    "id": "FIX-RT-05",
                    "category": "routing",
                    "title": "fixture routing atom: PRM receipt chain",
                    "symptoms": ["\u56de\u6267\u600e\u4e48\u7ec4\u5305",
                                 "PRM \u5224\u7ea7\u600e\u4e48\u6253"],
                    "keywords": ["PRM"],
                    "skills": [],
                    "mcp_tools": [],
                    "summary": "receipt assembly routes through the PRM "
                               "five-point chain",
                }],
                "mcp_routing": [],
            }, ensure_ascii=True) + "\n")

        # t01 covered class: fixture RT-05 symptom exact hit; plan
        # validates rc0 through the real subprocess gate 1 and passes
        # gate 2.
        card_cov = {
            "task_id": "cov-rt05-demo",
            "goal": "assemble the delivery receipt through the PRM chain",
            "symptoms": ["\u56de\u6267\u600e\u4e48\u7ec4\u5305",
                         "PRM \u5224\u7ea7\u600e\u4e48\u6253"],
        }
        try:
            result = issue_plan(card_cov, out_dir=plans_dir,
                                index_path=fixture_index_path,
                                gaps_path=gaps_path,
                                sediment_path=sediment_path,
                                derivations_dir=deriv_dir)
            spec_green = result["gate1"]["rc"] == 0
            cites_ok = any(ids for ids in result["cites"].values())
            gap_clean = not os.path.exists(gaps_path)
            ok &= _report(
                "t01", "covered class: plan issued, gate1 rc0 (real "
                "subprocess), gate2 cites an atom, no GAP row", (
                    result["status"] == "covered" and spec_green
                    and cites_ok and gap_clean),
                "covered + rc0 + cited + no gap row",
                ["status=%s" % result["status"],
                 "gate1_rc=%d" % result["gate1"]["rc"],
                 "cites=%s" % json.dumps(result["cites"]),
                 "gaps_exists=%s" % os.path.exists(gaps_path)])
        except PlannerRed as red:
            ok &= _report("t01", "covered class plan", False, "issued",
                          [r.line() for r in red.reds])

        # t02 uncovered class: gap-born draft still schema-bound (gate 1
        # rc0 via the real subprocess), GAP row registered open (HP1),
        # sedimentation contract carried on the row, exit path green.
        card_gap = {
            "task_id": "gap-class-demo",
            "goal": "a class no atom covers",
            "symptoms": ["totally-uncovered-symptom-xyz"],
        }
        try:
            result2 = issue_plan(card_gap, out_dir=plans_dir,
                                 index_path=fixture_index_path,
                                 gaps_path=gaps_path,
                                 sediment_path=sediment_path,
                                 derivations_dir=deriv_dir)
            rows = _registry_rows(gaps_path)
            open_rows = [r for r in rows if r.get("status") == "open"]
            ok &= _report(
                "t02", "uncovered class: gap draft issued (gate1 rc0), "
                "GAP-[PLAN]-[n] open at HP1, sedimentation contract on "
                "the row", (
                    result2["status"] == "gap"
                    and result2["gate1"]["rc"] == 0
                    and len(open_rows) == 1
                    and open_rows[0]["human_review_point"] == "HP1"
                    and "sediment" in open_rows[0]["contract"]
                    and open_rows[0]["gap_id"] == "GAP-PLAN-1"),
                "gap draft + open GAP-PLAN-1 row with contract",
                ["status=%s" % result2["status"],
                 "gate1_rc=%d" % result2["gate1"]["rc"],
                 json.dumps(open_rows)])
        except PlannerRed as red:
            ok &= _report("t02", "uncovered class plan", False,
                          "gap draft issued",
                          [r.line() for r in red.reds])

        # t03 atom-reference red: a hand-edited plan citing an unknown
        # atom id is refused (the T1-strength failure branch).
        bad_plan_path = os.path.join(work, "bad.plan.json")
        with open(bad_plan_path, "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(json.dumps({
                "wave": {"id": "bad-demo", "version": "1", "budget": 1,
                         "carrier": "dry_run"},
                "shared": None,
                "phases": [{"name": "p", "join": "seq", "seats": [],
                            "gates": []}],
                "plugins": {"before_intake": [], "after_route": [],
                            "ask_transform": [], "receipt_adjudicator": [],
                            "feedback_sink": []},
                "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                        "domain": "d"},
                "holes": [],
            }, ensure_ascii=True))
        atoms = lookup_surface(index_path=fixture_index_path,
                               sediment_path=sediment_path)
        reds_unknown = check_cited_ids_known(
            {"phases": [{"name": "p", "seats": [
                {"name": "s", "ask_template": "cites RT-99 bogus"}],
                "gates": [], "join": "seq"}]}, atoms)
        reds_min, _cites_min = check_atom_refs(
            {"phases": [{"name": "p", "seats": [
                {"name": "s", "ask_template": "cites RT-99 bogus"}],
                "gates": [], "join": "seq"}]}, atoms, gap_ids=())
        ok &= _report(
            "t03", "unknown atom cite is red and atom-less phase is red",
            (any(r.code == "PL-E-ATOM-UNKNOWN" for r in reds_unknown)
             and any(r.code == "PL-E-ATOM-UNCOVERED" for r in reds_min)),
            "PL-E-ATOM-UNKNOWN + PL-E-ATOM-UNCOVERED",
            [r.line() for r in reds_unknown + reds_min])

        # t04 sedimentation promotion: a gap-born plan promotes exactly
        # one atom; a covered plan refuses promotion.
        result_cov = issue_plan(card_cov, out_dir=plans_dir,
                                index_path=fixture_index_path,
                                gaps_path=os.path.join(work, "unused",
                                                       "gaps.jsonl"),
                                sediment_path=sediment_path,
                                derivations_dir=deriv_dir)
        result_gap = issue_plan(card_gap, out_dir=plans_dir,
                                index_path=fixture_index_path,
                                gaps_path=os.path.join(
                                    work, "gaps2", "GAP-PLAN-registry.jsonl"),
                                sediment_path=sediment_path,
                                derivations_dir=deriv_dir)
        atom = promote(card_gap, result_gap["plan"],
                       result_gap["plan_path"],
                       "receipts/gap-class-demo.receipt.md",
                       skills=["some-skill"], mcp_tools=[],
                       sediment_path=sediment_path)
        rows_after, _p = load_sediment(sediment_path)
        try:
            promote(card_cov, result_cov["plan"], result_cov["plan_path"],
                    "receipts/x.md", skills=[], mcp_tools=[],
                    sediment_path=sediment_path)
            promoted_refused = False
        except PlannerFault as fault:
            promoted_refused = fault.code == "PL-C7-PROMOTE-NOTGAP"
        ok &= _report(
            "t04", "promotion: one atom per green gap close; covered "
            "plan refuses", (
                atom["id"] == "SED-PLAN-1" and atom["status"] == "sediment"
                and len([r for r in rows_after
                         if r.get("status") == "sediment"]) == 1
                and promoted_refused
                and all(k in atom for k in SEDIMENT_CONTENT_KEYS)),
            "SED-PLAN-1 sediment row + covered refusal",
            [json.dumps(atom), "refused=%s" % promoted_refused])

        # t05 the promoted atom immediately joins the lookup surface and
        # the previously uncovered class becomes covered (growth loop).
        atoms2 = lookup_surface(index_path=fixture_index_path,
                                sediment_path=sediment_path)
        matches2, covered2 = match_atoms(card_gap, atoms2)
        ok &= _report(
            "t05", "promoted atom serves the lookup surface at once",
            covered2 and matches2 and matches2[0]["origin"] == "sediment",
            "covered via the sediment atom",
            [json.dumps(matches2[:1])])

        # t06 determinism: re-issuing with identical inputs (same card,
        # same directories) yields byte-identical plan bytes.
        det_dir = os.path.join(work, "d1")
        result_a = issue_plan(card_cov, out_dir=det_dir,
                              index_path=fixture_index_path,
                              gaps_path=os.path.join(work, "dg",
                                                     "gaps.jsonl"),
                              sediment_path=sediment_path,
                              derivations_dir=deriv_dir)
        with open(result_a["plan_path"], "rb") as handle:
            bytes_a = handle.read()
        result_b = issue_plan(card_cov, out_dir=det_dir,
                              index_path=fixture_index_path,
                              gaps_path=os.path.join(work, "dg",
                                                     "gaps.jsonl"),
                              sediment_path=sediment_path,
                              derivations_dir=deriv_dir)
        with open(result_b["plan_path"], "rb") as handle:
            bytes_b = handle.read()
        ok &= _report(
            "t06", "determinism: byte-identical plans for equal inputs",
            bytes_a == bytes_b,
            "identical bytes",
            ["%s vs %s bytes" % (len(bytes_a), len(bytes_b))])

        # t07 path-law v0.6(3) (fullrepair-20261213): an unconfigured
        # index (no --index, env unset) is a usage fault naming the env
        # var (rc 2 family), never a machine-pinned fallback.
        saved_env = os.environ.pop(ENV_INDEX, None)
        try:
            try:
                load_index(None)
                fault7, msg7 = False, "no fault raised"
            except PlannerFault as fault:
                fault7 = (fault.code == "PL-C7-INDEX-UNCONFIGURED"
                          and ENV_INDEX in fault.human)
                msg7 = fault.line()
        finally:
            if saved_env is not None:
                os.environ[ENV_INDEX] = saved_env
        ok &= _report(
            "t07", "unconfigured index -> usage fault naming the env var",
            fault7 and ENV_INDEX in msg7,
            "PL-C7-INDEX-UNCONFIGURED naming ROCWASH_PLANNER_INDEX",
            [msg7])

        # t08 loop-gate argv standalone completeness (the E6 deferred
        # residual, closed at the emission face): the issued plan's
        # check-atoms argv carries --index <abs resolution result> and
        # the gate re-runs green as a subprocess with the env var
        # scrubbed from its environment; with no index configured at
        # emission the argv stays exactly as before (no --index token).
        card_gate = {"task_id": "gate-argv-demo",
                     "goal": "loop-gate argv standalone probe",
                     "symptoms": ["\u56de\u6267\u600e\u4e48\u7ec4\u5305"]}
        gate_cmd, argv_bare, proc = None, None, None
        try:
            result_g = issue_plan(card_gate, out_dir=plans_dir,
                                  index_path=fixture_index_path,
                                  gaps_path=gaps_path,
                                  sediment_path=sediment_path,
                                  derivations_dir=deriv_dir)
            gate_cmd = result_g["plan"]["phases"][0]["gates"][0]["cmd"]
            gate_env = {k: v for k, v in os.environ.items()
                        if k != ENV_INDEX}
            proc = subprocess.run(gate_cmd, capture_output=True,
                                  env=gate_env)
        except PlannerRed as red:
            ok &= _report("t08", "loop-gate argv emission", False,
                          "issued",
                          [r.line() for r in red.reds])
        saved_env = os.environ.pop(ENV_INDEX, None)
        try:
            argv_bare = build_plan(card_gate, [], [], None,
                                   plan_path=os.path.join(
                                       work, "bare.plan.json")
                                   )[0]["phases"][0]["gates"][0]["cmd"]
        finally:
            if saved_env is not None:
                os.environ[ENV_INDEX] = saved_env
        idx_at = gate_cmd.index("--index") if gate_cmd and \
            "--index" in gate_cmd else -1
        ok &= _report(
            "t08", "gate argv carries --index <abs fixture> and reruns "
            "rc0 with env scrubbed; unconfigured emission stays "
            "argv-unchanged", (
                idx_at >= 0
                and gate_cmd[idx_at + 1] == os.path.abspath(
                    fixture_index_path)
                and proc is not None and proc.returncode == 0
                and b"GREEN planner check-atoms" in proc.stdout
                and "--index" not in argv_bare),
            "--index <abs fixture> in argv + subprocess rc0 (env "
            "scrubbed) + bare argv without --index",
            ["argv=%s" % gate_cmd,
             "rc=%s" % (proc.returncode if proc else "n/a"),
             "bare_has_index=%s" % ("--index" in argv_bare)])
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("planner selftest:", "PASS" if ok else "RED")
    return RC_OK if ok else RC_RED


if __name__ == "__main__":
    sys.exit(main())
