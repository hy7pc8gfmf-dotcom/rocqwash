#!/usr/bin/env python3
# -*- coding: ascii -*-
"""ask_transform: candidate-injection plugin for the rwf ask_transform slot.

This face is the ask_transform slot plugin of the coordination engine: it
rewrites the ask text a seat receives (engine/plugins/README.md, section 2)
by appending one mechanical CANDIDATE BLOCK to it.  Zero LLM: every
candidate is a deterministic function of (ask text, stage name, context
fields, source records).  Pure stdlib, zero network, zero subprocess.

Protocol surfaces (one implementation, three doors; the prm_close.py
precedent of this directory):
    transform(ask, stage, context)  slot contract named by the
                                    dispatching ask: returns
                                    {"ask": <new ask text>,
                                     "candidate_block": <block dict>}.
    run(context)                    the rwf-plugins/1 script-plugin
                                    protocol (registry.py: a JSON-able
                                    dict in, the new stage context out).
                                    context carries required
                                    {"ask", "stage"} plus optional
                                    {"symptoms", "keywords", "text",
                                     "index", "atoms", "cap"}; the result
                                    fields are merged over the context
                                    and every other key passes through
                                    untouched (shared stage context,
                                    README.md section 7 precedent).
    HOOK(ctx)                       the runner hook protocol
                                    (engine/rwf_run.py _run_hooks): reads
                                    the ask file named by ctx["ask_path"],
                                    appends the rendered block to it
                                    (append-only: the issued ask bytes
                                    stay a prefix -- the engine pins
                                    ask_sha256 before the hook runs), and
                                    returns {"verdict": "ok"|"red",
                                    "note": ...}.  A red verdict is a
                                    value: the engine turns it into its
                                    RW-C7-HOOK-RED red line; this face
                                    never raises through the hook door.

Candidate sourcing order (the dispatching ask, verbatim; resolution
contract repaired at fullrepair-20261213, path-law v0.6(3))
--------------------------------------------------------
    1. the unified corpus index -- resolved as context/--index > env
       ROCWASH_ASK_TRANSFORM_INDEX > none (no machine-pinned default:
       the corpus lives outside this repository, and the old absolute
       default was a hosted landmine).  An unconfigured index is the
       honest gap row "index-unconfigured" naming the env var.  Filter
       the index document records whose symptoms / skills / mcp_tools
       match the stage context; cap the candidate list at 8 cards (hard
       ceiling: a cap request above 8 is a usage fault, never a silent
       clamp).
    2. if the index is unconfigured / absent / unreadable / unusable ->
       derive the candidates from the routing atoms
       (DEFAULT_ATOMS = the md5-pinned in-repo copy
       install/hooks/atoms/routing.jsonl, derived from this script's own
       location, the skill_query 90fac64 technique; context/--index-env
       override).  Same matching, same cap.
    3. if both sources are unavailable -> an honest empty block plus GAP
       registration (GAP-[ROUND3]-ASKTRANS-CANDIDATES rows naming each
       missing source).  An empty result is a value, not a failure.  If
       NEITHER source is even configured (no explicit path, no env var,
       and the in-repo atoms pin is gone from a broken checkout), that
       is a usage fault (rc 2) naming both env vars -- "no candidates
       possible and nothing configured" is a caller error, not a value.

Card shape (strict, exactly four keys per card)
-----------------------------------------------
    {"name":       record id (stable join key back into the source),
     "kind":       "face" | "skill" | "channel",
     "activation": the call form -- the MCP tool name for a channel,
                   "Skill <name>" for a skill, the file path for a face,
     "why_now":    mechanical derivation: the stage name plus the matched
                   faces (matched_on), never a fabricated narrative}

kind mapping (documented binding rule of this face, keyed on the record's
own fields): mcp_tools non-empty -> channel (the affordance is a tool
call); else skills non-empty or category == "skill" -> skill; else face
(read-the-record).  A record with both tools and skills maps to channel
and its activation carries the first tool; the skill stays reachable
through the record id in the source.

Matching (mechanical, containment both directions)
--------------------------------------------------
    match text = lower(ask + stage + context symptoms/keywords/text)
    record symptom hit  -> +2, matched_on "symptom:<text>"
    record skill hit    -> +2, matched_on "skill:<name>"
    mcp tool hit        -> +1, matched_on "tool:<full name>"
                           (full name or the bare suffix after the last
                           "__", bare guarded to >= 4 chars)
    rank: score desc, then name asc; cap 8.  Zero hits from a loaded
    source is status "EMPTY" (a sourced zero, no GAP row); sources
    absent are the GAP rows.  Determinism: no clock in the logic, same
    inputs -> byte-identical canonical JSON; the emitted scaffold
    strings carry no timestamp / run id / counter (the rwf_spec R2
    volatile discipline; the DEFAULT_INDEX / DEFAULT_ATOMS path
    constants are verbatim passthrough naming, the task_intake.py v05
    precedent).

Block dict shape
----------------
    {"block_version": "ask-transform-candidates/1",
     "slot":          "ask_transform",
     "stage":         <stage name>,
     "status":        "GREEN" | "EMPTY" | "EMPTY-GAP",
     "source":        "index" | "routing-atoms" | "none",
     "source_ref":    <source path or None>,
     "cap":           <= 8,
     "candidates":    [card...],
     "gaps":          [{"gap_id", "kind", "reason"}...],
     "rendered":      the exact text appended to the ask (markers
                      BLOCK_MARK_BEGIN / BLOCK_MARK_END, gap lines keep
                      the engine two-form "GAP <id> kind=<k> :: <r>")}

Exit codes
----------
    0  transform assembled (GREEN / EMPTY / EMPTY-GAP are all values)
    2  usage fault (bad ask / stage / context / cap; field named)

Registration
------------
    Registered through the fragment
    engine/plugins/registry-fragments/ask-transform.json
    {"slot": "ask_transform", "plugin": "ask_transform.py",
     "note": "merge into registry.json at rwf v0.1 integration"} --
    the sibling registry.json is owned by the in-flight rwf v0.1 build
    and is NOT edited by this wave; the fragment is the legal staging
    seat until that integration lands.  Entry form is checked by the
    spec face rule R5 (rwf_spec.py: a script path must exist on disk)
    and the load-time semantics by registry.py (a script plugin must
    expose run(context)).
"""

import argparse
import json
import os
import sys

FACE = "ask_transform"
SLOT = "ask_transform"
BLOCK_VERSION = "ask-transform-candidates/1"
BLOCK_MARK_BEGIN = "=== CANDIDATE BLOCK (ask_transform) ==="
BLOCK_MARK_END = "=== END CANDIDATE BLOCK ==="
RC_OK = 0
RC_USAGE = 2

# Repo-relative path derivation (path-law v0.6(3); the skill_query
# 90fac64 technique -- the machine-pinned absolute defaults were a
# hosted-environment landmine, repaired fullrepair-20261213):
#   DEFAULT_INDEX = None    the unified round-3 corpus index lives
#                           OUTSIDE this repository; there is no honest
#                           built-in default.  Resolution is
#                           --index/context > env ROCWASH_ASK_TRANSFORM_
#                           INDEX > none; an unconfigured index is
#                           recorded as the honest gap row
#                           "index-unconfigured" naming the env var (the
#                           sourcing chain then falls to the routing
#                           atoms), never a machine pin.
#   DEFAULT_ATOMS           the md5-pinned in-repo copy of the routing
#                           atoms (install/hooks/atoms/routing.jsonl,
#                           pinned by install/hooks/tokens.json basis;
#                           any checkout, hosted CI included, reads its
#                           committed copy).
_REPO_ROOT = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir))
DEFAULT_INDEX = None
DEFAULT_ATOMS = os.path.join(_REPO_ROOT, "install", "hooks", "atoms",
                             "routing.jsonl")
ENV_INDEX = "ROCWASH_ASK_TRANSFORM_INDEX"
ENV_ATOMS = "ROCWASH_ASK_TRANSFORM_ATOMS"

MAX_CANDIDATES = 8
KINDS = ("face", "skill", "channel")
GAP_ID = "GAP-[ROUND3]-ASKTRANS-CANDIDATES"
CONTEXT_KEYS = ("symptoms", "keywords", "text", "index", "atoms", "cap")
SKILL_ID_PREFIX = "r3-skill-"


class AskTransformUsageError(Exception):
    """Bad ask / stage / context / cap; callers exit 2 with the field named."""


def canonical_json(obj):
    """Deterministic serialization for equality and output."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)


def resolve_source(explicit, env_name, default):
    """Source path: explicit arg > env var > built-in default."""
    if explicit:
        return explicit
    env = os.environ.get(env_name, "")
    if env:
        return env
    return default


def _gap(kind, reason):
    return {"gap_id": GAP_ID, "kind": kind, "reason": reason}


def load_index(path):
    """Load the unified index documents; returns (records, gap-or-None)."""
    if not os.path.isfile(path):
        return [], _gap("index-missing",
                        "unified index not present at %s" % path)
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        index = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return [], _gap("index-unreadable",
                        "index bytes not valid UTF-8 JSON at %s: %s"
                        % (path, exc))
    if not isinstance(index, dict):
        return [], _gap("index-unusable",
                        "index root is not a JSON object at %s" % path)
    documents = index.get("documents")
    if not isinstance(documents, list) or not documents:
        return [], _gap("index-unusable",
                        "index carries no usable documents list at %s" % path)
    records = [doc for doc in documents
               if isinstance(doc, dict) and isinstance(doc.get("id"), str)]
    if not records:
        return [], _gap("index-unusable",
                        "index documents carry no string ids at %s" % path)
    return records, None


def load_atoms(path):
    """Load the routing atoms (JSONL); returns (records, gap-or-None)."""
    if not os.path.isfile(path):
        return [], _gap("atoms-missing",
                        "routing atoms not present at %s" % path)
    records = []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                text = line.strip()
                if not text:
                    continue
                row = json.loads(text)
                if isinstance(row, dict) and isinstance(row.get("id"), str):
                    records.append(row)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return [], _gap("atoms-unreadable",
                        "routing atoms not valid UTF-8 JSONL at %s: %s"
                        % (path, exc))
    if not records:
        return [], _gap("atoms-unusable",
                        "routing atoms carry no usable records at %s" % path)
    return records, None


def match_text(ask, stage, context):
    """Lowered matching material: ask + stage + context fields."""
    parts = [ask, stage]
    for key in ("symptoms", "keywords"):
        parts.extend(str(v) for v in context.get(key) or [])
    text = context.get("text")
    if text:
        parts.append(text)
    return "\n".join(parts).lower()


def score_record(record, text):
    """Mechanical score over the three contract faces; (score, matched_on)."""
    score = 0
    matched_on = []
    for symptom in record.get("symptoms") or []:
        if isinstance(symptom, str) and len(symptom) >= 2 \
                and symptom.lower() in text:
            score += 2
            matched_on.append("symptom:%s" % symptom)
    for skill in record.get("skills") or []:
        if isinstance(skill, str) and skill and skill.lower() in text:
            score += 2
            matched_on.append("skill:%s" % skill)
    for tool in record.get("mcp_tools") or []:
        if not isinstance(tool, str) or not tool:
            continue
        full = tool.lower()
        bare = full.rsplit("__", 1)[-1]
        if full in text or (len(bare) >= 4 and bare in text):
            score += 1
            matched_on.append("tool:%s" % tool)
    return score, matched_on


def kind_of(record):
    """kind mapping: tools -> channel; skills/skill-category -> skill; face."""
    if record.get("mcp_tools"):
        return "channel"
    if record.get("skills") or record.get("category") == "skill":
        return "skill"
    return "face"


def activation_of(record):
    """The call form: tool name / Skill name / file path (first pick)."""
    tools = [t for t in (record.get("mcp_tools") or []) if isinstance(t, str)]
    if tools:
        return tools[0]
    skills = [s for s in (record.get("skills") or []) if isinstance(s, str)
              and s]
    if skills:
        return "Skill %s" % skills[0]
    record_id = record.get("id") or ""
    if record.get("category") == "skill":
        derived = record_id[len(SKILL_ID_PREFIX):] \
            if record_id.startswith(SKILL_ID_PREFIX) else record_id
        return "Skill %s" % derived
    path = record.get("abs_path") or record.get("rel_path") \
        or record.get("source_path") or ""
    return path


def build_candidates(records, text, stage, cap):
    """Ranked, capped candidate cards; deterministic order."""
    scored = []
    for record in records:
        score, matched_on = score_record(record, text)
        if score > 0:
            scored.append((record, score, matched_on))
    scored.sort(key=lambda triple: (-triple[1], triple[0].get("id", "")))
    candidates = []
    for record, score, matched_on in scored[:cap]:
        candidates.append({
            "name": record.get("id"),
            "kind": kind_of(record),
            "activation": activation_of(record),
            "why_now": "matched stage '%s' on: %s"
                       % (stage, "; ".join(matched_on[:3])),
        })
    return candidates


def render_block(block):
    """The exact text appended to the ask (ASCII markers, verbatim data)."""
    lines = ["", BLOCK_MARK_BEGIN,
             "stage=%s source=%s status=%s candidates=%d cap=%d"
             % (block["stage"], block["source"], block["status"],
                len(block["candidates"]), block["cap"])]
    for card in block["candidates"]:
        lines.append("- name=%s kind=%s" % (card["name"], card["kind"]))
        lines.append("  activation=%s" % card["activation"])
        lines.append("  why_now=%s" % card["why_now"])
    for gap in block["gaps"]:
        lines.append("GAP %s kind=%s :: %s"
                     % (gap["gap_id"], gap["kind"], gap["reason"]))
    lines.append(BLOCK_MARK_END)
    return "\n".join(lines) + "\n"


def _validate_context(context):
    """Strict value checks on the known keys; unknown keys pass through."""
    if context is None:
        return {}
    if not isinstance(context, dict):
        raise AskTransformUsageError(
            "context must be a JSON object (dict), got %s"
            % type(context).__name__)
    for key in ("symptoms", "keywords"):
        value = context.get(key)
        if value is None:
            continue
        if not isinstance(value, list) or any(
                not isinstance(v, str) or v == "" for v in value):
            raise AskTransformUsageError(
                "context.%s must be a list of non-empty strings, got %r"
                % (key, value))
    text = context.get("text")
    if text is not None and not isinstance(text, str):
        raise AskTransformUsageError(
            "context.text must be a string, got %r" % (text,))
    for key in ("index", "atoms"):
        value = context.get(key)
        if value is not None and not (isinstance(value, str) and value):
            raise AskTransformUsageError(
                "context.%s must be a non-empty string path, got %r"
                % (key, value))
    cap = context.get("cap")
    if cap is not None:
        if not isinstance(cap, int) or isinstance(cap, bool):
            raise AskTransformUsageError(
                "context.cap must be an int in 1..%d, got %r"
                % (MAX_CANDIDATES, cap))
        if cap < 1 or cap > MAX_CANDIDATES:
            raise AskTransformUsageError(
                "context.cap %d outside 1..%d (hard ceiling of the "
                "dispatching ask; no silent clamp)" % (cap, MAX_CANDIDATES))
    return context


def transform(ask, stage, context=None):
    """Slot contract: append the CANDIDATE BLOCK to the seat ask.

    Returns {"ask": new ask text, "candidate_block": block dict}.
    Raises AskTransformUsageError on a bad ask / stage / context (rc2
    family); a missing source is a value (EMPTY-GAP + GAP rows), not a
    raise.
    """
    if not isinstance(ask, str) or ask == "":
        raise AskTransformUsageError(
            "ask must be a non-empty string, got %r" % (ask,))
    if not isinstance(stage, str) or stage == "":
        raise AskTransformUsageError(
            "stage must be a non-empty string, got %r" % (stage,))
    context = _validate_context(context)
    cap = context.get("cap")
    if cap is None:
        cap = MAX_CANDIDATES

    text = match_text(ask, stage, context)
    gaps = []

    index_path = resolve_source(context.get("index"), ENV_INDEX,
                                DEFAULT_INDEX)
    if index_path is None:
        gap = _gap(
            "index-unconfigured",
            "no unified index configured: set %s or pass index in the "
            "context (no built-in default; the machine-pinned absolute "
            "default was removed at fullrepair-20261213, path-law "
            "v0.6(3))" % ENV_INDEX)
    else:
        records, gap = load_index(index_path)
    if gap is None:
        source, source_ref = "index", index_path
        candidates = build_candidates(records, text, stage, cap)
    else:
        gaps.append(gap)
        atoms_path = resolve_source(context.get("atoms"), ENV_ATOMS,
                                    DEFAULT_ATOMS)
        if atoms_path is None:
            raise AskTransformUsageError(
                "no candidate source configured: the unified index is "
                "unresolved (%s: %s) and neither atoms were given nor %s "
                "is set, and the in-repo atoms pin is gone; set "
                "%s / %s or pass index/atoms in the context"
                % (gap["kind"], gap["reason"][:60], ENV_ATOMS, ENV_INDEX,
                   ENV_ATOMS))
        records, atoms_gap = load_atoms(atoms_path)
        shown_index = index_path if index_path else "(unconfigured)"
        if atoms_gap is None:
            gaps.append(_gap(
                "index-absent-fallback-atoms",
                "unified index unavailable at %s (%s: %s); candidates "
                "derived from the routing atoms at %s"
                % (shown_index, gap["kind"], gap["reason"], atoms_path)))
            source, source_ref = "routing-atoms", atoms_path
            candidates = build_candidates(records, text, stage, cap)
        else:
            gaps.append(atoms_gap)
            gaps.append(_gap(
                "no-source",
                "both candidate sources unavailable: unified index at %s "
                "and routing atoms at %s; honest empty block, no "
                "candidates invented" % (shown_index, atoms_path)))
            source, source_ref = "none", None
            candidates = []

    if candidates:
        status = "GREEN"
    elif source == "none":
        status = "EMPTY-GAP"
    else:
        status = "EMPTY"
    block = {
        "block_version": BLOCK_VERSION,
        "slot": SLOT,
        "stage": stage,
        "status": status,
        "source": source,
        "source_ref": source_ref,
        "cap": cap,
        "candidates": candidates,
        "gaps": gaps,
    }
    rendered = render_block(block)
    block["rendered"] = rendered
    return {"ask": ask + rendered, "candidate_block": block}


def run(context):
    """Script-plugin protocol adapter (rwf-plugins/1, sibling registry.py).

    context is a JSON-able dict: required {"ask", "stage"}; optional
    {"symptoms", "keywords", "text", "index", "atoms", "cap"}.  Every
    other key of the shared stage context passes through untouched
    (README.md section 7 precedent).  Returns the new stage context: the
    input context with "ask" replaced by the transformed text and the
    "candidate_block" field merged over it.  A bad context raises
    AskTransformUsageError; the registry reports it as the loud PL-R red
    naming this plugin and the slot.
    """
    if not isinstance(context, dict):
        raise AskTransformUsageError(
            "run(context) requires a JSON-able dict context, got %s"
            % type(context).__name__)
    ask = context.get("ask")
    if not isinstance(ask, str) or ask == "":
        raise AskTransformUsageError(
            "run(context).ask must be a non-empty string, got %r" % (ask,))
    stage = context.get("stage")
    if not isinstance(stage, str) or stage == "":
        raise AskTransformUsageError(
            "run(context).stage must be a non-empty string, got %r"
            % (stage,))
    known = {key: context[key] for key in CONTEXT_KEYS if key in context}
    result = transform(ask, stage, known)
    merged = dict(context)
    merged.update(result)
    return merged


def HOOK(ctx):
    """Runner hook protocol (engine/rwf_run.py _run_hooks contract).

    Reads the ask file named by ctx["ask_path"], appends the rendered
    block (append-only: the issued ask bytes stay a prefix), returns
    {"verdict": "ok"|"red", "note": ...}.  Never raises: a red verdict is
    a value the engine turns into its RW-C7-HOOK-RED red line.
    """
    if not isinstance(ctx, dict):
        return {"verdict": "red",
                "note": "HOOK requires a dict ctx, got %s"
                        % type(ctx).__name__}
    ask_path = ctx.get("ask_path")
    if not (isinstance(ask_path, str) and ask_path):
        return {"verdict": "red",
                "note": "ctx carries no ask_path; the transform cannot "
                        "find the ask text"}
    if not os.path.isfile(ask_path):
        return {"verdict": "red",
                "note": "ask_path is not a file: %s" % ask_path}
    try:
        with open(ask_path, "r", encoding="utf-8") as handle:
            ask = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        return {"verdict": "red",
                "note": "ask unreadable at %s: %s" % (ask_path, exc)}
    stage = ctx.get("phase.name") or ctx.get("seat.name") or "unknown"
    try:
        result = transform(ask, str(stage), {})
    except AskTransformUsageError as exc:
        return {"verdict": "red", "note": "transform refused: %s" % exc}
    rendered = result["candidate_block"]["rendered"]
    try:
        with open(ask_path, "a", encoding="utf-8") as handle:
            handle.write(rendered)
    except OSError as exc:
        return {"verdict": "red",
                "note": "ask append failed at %s: %s" % (ask_path, exc)}
    block = result["candidate_block"]
    return {"verdict": "ok",
            "note": "appended %d candidate(s) (source=%s status=%s) to %s"
                    % (len(block["candidates"]), block["source"],
                       block["status"], os.path.basename(ask_path))}


# ---------------------------------------------------------------------------
# CLI.
# ---------------------------------------------------------------------------

def _cmd_transform(args):
    try:
        with open(args.ask_file, "r", encoding="utf-8") as handle:
            ask = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("FAULT ask_transform: ask file unreadable or not "
                         "valid UTF-8 at %s: %s\n" % (args.ask_file, exc))
        return RC_USAGE
    context = {}
    if args.context:
        try:
            with open(args.context, "r", encoding="utf-8") as handle:
                context = json.load(handle)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            sys.stderr.write("FAULT ask_transform: context file unreadable "
                             "or not valid UTF-8 JSON at %s: %s\n"
                             % (args.context, exc))
            return RC_USAGE
        if not isinstance(context, dict):
            sys.stderr.write("FAULT ask_transform: context file must hold a "
                             "JSON object\n")
            return RC_USAGE
    if args.index:
        context["index"] = args.index
    if args.atoms:
        context["atoms"] = args.atoms
    if args.cap is not None:
        context["cap"] = args.cap
    try:
        result = transform(ask, args.stage, context)
    except AskTransformUsageError as exc:
        sys.stderr.write("FAULT ask_transform: %s\n" % exc)
        return RC_USAGE
    # Locale-proof canonical stdout: ensure_ascii=True keeps the emitted
    # bytes identical on every console codepage (the CJK record data rides
    # as \uXXXX escapes; consumers decode the JSON, not the console).
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    block = result["candidate_block"]
    print("ASKTRANS %s source=%s candidates=%d"
          % (block["status"], block["source"], len(block["candidates"])))
    return RC_OK


# ---------------------------------------------------------------------------
# Selftest.
# ---------------------------------------------------------------------------

def _fixture_index():
    """Deterministic mini corpus for the selftest (fixture, not the real one)."""
    def rec(rid, category, symptoms, skills=(), tools=(), summary=""):
        return {"id": rid, "category": category,
                "rel_path": "rel/%s" % rid,
                "abs_path": "D:/fixture/%s.md" % rid,
                "source_path": "D:/fixture/%s.md#L1-L2" % rid,
                "title": "fixture %s" % rid, "md5": "a" * 32,
                "keywords": (rid,), "symptoms": list(symptoms),
                "skills": list(skills), "mcp_tools": list(tools),
                "summary": summary}

    documents = [
        rec("FIX-CH-01", "process", ("compile too slow",),
            tools=("mcp__rocqwash__ci_triage",)),
        rec("FIX-CH-02", "process", ("compile too slow",),
            tools=("mcp__rocqwash__rocq_build",)),
        rec("FIX-CH-03", "process", ("compile too slow",),
            tools=("mcp__rocqwash__abl1_4b_compile",)),
        rec("FIX-SK-01", "skill", ("compile too slow",),
            skills=("fix-skill-one",)),
        rec("FIX-SK-02", "skill", ("compile too slow",),
            skills=("fix-skill-two",)),
        rec("FIX-FACE-01", "doc", ("compile too slow",)),
        rec("FIX-FACE-02", "doc", ("compile too slow",)),
        rec("FIX-FACE-03", "doc", ("compile too slow",)),
        rec("FIX-FACE-04", "doc", ("compile too slow",)),
        rec("FIX-FACE-05", "doc", ("compile too slow",)),
        rec("FIX-FACE-06", "doc", ("compile too slow",)),
        rec("FIX-FACE-07", "doc", ("compile too slow",)),
        rec("FIX-OTHER", "doc", ("unrelated thing",)),
    ]
    return {"schema": "cw.techdoc-vault-index/2.1", "vault": "fixture",
            "built_at": "2026-01-01 00:00:00", "documents": documents,
            "mcp_routing": [], "total_docs": len(documents)}


def _fixture_atoms_lines():
    return [
        json.dumps({"id": "FA-01", "title": "atoms ci",
                    "symptoms": ["ci redline"],
                    "skills": ["cw-ci-sop"],
                    "mcp_tools": ["mcp__rocqwash__ci_triage"],
                    "summary": "ci triage route",
                    "abs_path": "D:/fixture/atoms/FA-01.jsonl"},
                   ensure_ascii=False, sort_keys=True),
        json.dumps({"id": "FA-02", "title": "atoms compile",
                    "symptoms": ["compile too slow"],
                    "skills": [], "mcp_tools": [],
                    "summary": "compile route",
                    "abs_path": "D:/fixture/atoms/FA-02.jsonl"},
                   ensure_ascii=False, sort_keys=True),
    ]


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
    tmp = tempfile.mkdtemp(prefix="ask_transform_selftest_")
    try:
        # v00 path-law v0.6(3): no machine-pinned absolute default index
        # (the corpus lives outside the repo); the atoms pin derives from
        # this script's own location into the repo (skill_query 90fac64
        # technique) and lands inside install/hooks/atoms/.
        ok00 = (DEFAULT_INDEX is None
                and "D:/" not in repr(DEFAULT_ATOMS)
                and DEFAULT_ATOMS.endswith(os.path.join(
                    "install", "hooks", "atoms", "routing.jsonl"))
                and DEFAULT_ATOMS.startswith(_REPO_ROOT))
        results.append(_report("v00", "repo-derived atoms pin, no machine "
                               "index default", ok00,
                               "DEFAULT_INDEX=None; DEFAULT_ATOMS inside "
                               "<repo>/install/hooks/atoms/",
                               [str(DEFAULT_INDEX), DEFAULT_ATOMS]))

        fixture_path = os.path.join(tmp, "fixture_index.json")
        with open(fixture_path, "w", encoding="utf-8") as handle:
            json.dump(_fixture_index(), handle, ensure_ascii=False)
        atoms_path = os.path.join(tmp, "fixture_atoms.jsonl")
        with open(atoms_path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(_fixture_atoms_lines()) + "\n")

        ask1 = "seat ask: fix-skill-one trigger, compile too slow now"
        r1 = transform(ask1, "st1", {"index": fixture_path})
        b1 = r1["candidate_block"]

        # v01 well-formed block: strict four-key cards, closed kind set,
        # deterministic rank (score desc, then name asc), rendered markers.
        want_order = ["FIX-SK-01", "FIX-CH-01", "FIX-CH-02", "FIX-CH-03",
                      "FIX-FACE-01", "FIX-FACE-02", "FIX-FACE-03",
                      "FIX-FACE-04"]
        shape_ok = all(set(c) == {"name", "kind", "activation", "why_now"}
                       for c in b1["candidates"]) \
            and all(c["kind"] in KINDS for c in b1["candidates"])
        kinds = {c["name"]: c["kind"] for c in b1["candidates"]}
        acts = {c["name"]: c["activation"] for c in b1["candidates"]}
        ok01 = (b1["status"] == "GREEN" and b1["source"] == "index"
                and not b1["gaps"] and b1["cap"] == MAX_CANDIDATES
                and [c["name"] for c in b1["candidates"]] == want_order
                and shape_ok
                and kinds["FIX-SK-01"] == "skill"
                and acts["FIX-SK-01"] == "Skill fix-skill-one"
                and kinds["FIX-CH-01"] == "channel"
                and acts["FIX-CH-01"] == "mcp__rocqwash__ci_triage"
                and kinds["FIX-FACE-01"] == "face"
                and acts["FIX-FACE-01"] == "D:/fixture/FIX-FACE-01.md"
                and r1["ask"].startswith(ask1)
                and r1["ask"].endswith(b1["rendered"])
                and BLOCK_MARK_BEGIN in r1["ask"]
                and BLOCK_MARK_END in r1["ask"]
                and all("stage 'st1'" in c["why_now"]
                        for c in b1["candidates"]))
        results.append(_report("v01", "well-formed candidate block", ok01,
                               "8 strict cards, kinds face/skill/channel, "
                               "markers, stage in why_now",
                               [b1["status"], b1["source"],
                                str([c["name"] for c in b1["candidates"]])]))

        # v02 cap discipline: 12 matches cap at 8; explicit cap=3 honored;
        # cap above the ceiling / below 1 / non-int are usage faults.
        r2a = transform(ask1, "st1", {"index": fixture_path})
        r2b = transform(ask1, "st1", {"index": fixture_path, "cap": 3})
        faults = []
        for tag, ctx in (("cap9", {"index": fixture_path, "cap": 9}),
                         ("cap0", {"index": fixture_path, "cap": 0}),
                         ("capstr", {"index": fixture_path, "cap": "3"}),
                         ("capbool", {"index": fixture_path, "cap": True})):
            try:
                transform(ask1, "st1", ctx)
                faults.append("%s:no-fault" % tag)
            except AskTransformUsageError:
                faults.append("%s:fault" % tag)
        ok02 = (len(r2a["candidate_block"]["candidates"]) == 8
                and len(r2b["candidate_block"]["candidates"]) == 3
                and all(f.endswith(":fault") for f in faults)
                and len(faults) == 4)
        results.append(_report("v02", "cap respected + ceiling enforced",
                               ok02, "12 matches -> 8; cap=3 -> 3; "
                               "4/4 usage faults",
                               [str(len(r2a["candidate_block"]["candidates"])),
                                str(len(r2b["candidate_block"]["candidates"])),
                                ",".join(faults)]))

        # v03 both sources absent (explicit paths) -> honest EMPTY-GAP +
        # GAP registration; the unconfigured-no-source case (nothing
        # given, env unset, repo pin gone) is the rc2 usage fault naming
        # both env vars.
        r3 = transform(ask1, "st1",
                       {"index": os.path.join(tmp, "absent.json"),
                        "atoms": os.path.join(tmp, "absent.jsonl")})
        b3 = r3["candidate_block"]
        ok03 = (b3["status"] == "EMPTY-GAP" and b3["source"] == "none"
                and b3["candidates"] == []
                and all(g["gap_id"] == GAP_ID for g in b3["gaps"])
                and any(g["kind"] == "index-missing" for g in b3["gaps"])
                and any(g["kind"] == "atoms-missing" for g in b3["gaps"])
                and "GAP %s" % GAP_ID in r3["ask"]
                and r3["ask"].startswith(ask1))
        results.append(_report("v03", "both sources absent -> EMPTY-GAP",
                               ok03,
                               "EMPTY-GAP, gap rows + GAP line in ask",
                               [b3["status"],
                                ",".join(g["kind"] for g in b3["gaps"])]))

        # v03b nothing configured at all: index unconfigured -> the honest
        # gap row naming the env var (chain proceeds); with even the repo
        # atoms pin gone (simulated: DEFAULT_ATOMS=None, env unset) the
        # usage fault (rc2 family) names both env vars (path-law v0.6(3)
        # form; "no candidates possible and nothing configured" is a
        # caller error, not a value).
        saved_env_i = os.environ.pop(ENV_INDEX, None)
        saved_env_a = os.environ.pop(ENV_ATOMS, None)
        try:
            r3b = transform(ask1, "st1", {"atoms": atoms_path})
            b3b = r3b["candidate_block"]
            unconf_row = [g for g in b3b["gaps"]
                          if g["kind"] == "index-unconfigured"]
            old_atoms = globals()["DEFAULT_ATOMS"]
            try:
                globals()["DEFAULT_ATOMS"] = None
                try:
                    transform(ask1, "st1", {})
                    fault3b, msg3b = False, "no fault raised"
                except AskTransformUsageError as exc:
                    fault3b, msg3b = True, str(exc)
            finally:
                globals()["DEFAULT_ATOMS"] = old_atoms
        finally:
            if saved_env_i is not None:
                os.environ[ENV_INDEX] = saved_env_i
            if saved_env_a is not None:
                os.environ[ENV_ATOMS] = saved_env_a
        results.append(_report(
            "v03b", "unconfigured index gap row + nothing-configured rc2",
            bool(unconf_row) and ENV_INDEX in unconf_row[0]["reason"]
            and fault3b and ENV_INDEX in msg3b and ENV_ATOMS in msg3b,
            "index-unconfigured gap naming the env; then usage fault "
            "naming both env vars",
            [b3b["status"],
             unconf_row[0]["kind"] if unconf_row else "no-row",
             msg3b[:100]]))

        # v04 index absent, atoms present -> routing-atoms source + the
        # honest fallback gap row.
        r4 = transform("ci redline triage", "st1",
                       {"index": os.path.join(tmp, "absent.json"),
                        "atoms": atoms_path})
        b4 = r4["candidate_block"]
        ok04 = (b4["status"] == "GREEN" and b4["source"] == "routing-atoms"
                and len(b4["candidates"]) == 1
                and b4["candidates"][0]["name"] == "FA-01"
                and b4["candidates"][0]["kind"] == "channel"
                and b4["candidates"][0]["activation"]
                == "mcp__rocqwash__ci_triage"
                and any(g["kind"] == "index-absent-fallback-atoms"
                        for g in b4["gaps"]))
        results.append(_report(
            "v04", "index absent -> routing atoms fallback", ok04,
            "GREEN source=routing-atoms, FA-01 channel, fallback gap row",
            [b4["status"], b4["source"],
             str([c["name"] for c in b4["candidates"]])]))

        # v05 sourced zero-match -> honest EMPTY (a sourced zero is a
        # value, not a GAP).
        r5 = transform("unrelated quarterly budget talk", "st1",
                       {"index": fixture_path})
        b5 = r5["candidate_block"]
        ok05 = (b5["status"] == "EMPTY" and b5["source"] == "index"
                and b5["candidates"] == [] and b5["gaps"] == [])
        results.append(_report("v05", "sourced zero-match -> EMPTY", ok05,
                               "EMPTY, no candidates, no gap rows",
                               [b5["status"], str(len(b5["gaps"]))]))

        # v06 determinism + volatile screen on the scaffold strings (the
        # rwf_spec R2 discipline; path constants are verbatim passthrough
        # naming, the task_intake v05 precedent).
        ra = transform(ask1, "st1", {"index": fixture_path})
        rb = transform(ask1, "st1", {"index": fixture_path})
        same = canonical_json(ra) == canonical_json(rb)
        scaffold = "\n".join([BLOCK_VERSION, BLOCK_MARK_BEGIN,
                              BLOCK_MARK_END, GAP_ID,
                              "stage=%s source=%s status=%s candidates=%d "
                              "cap=%d", "- name=%s kind=%s",
                              "  activation=%s", "  why_now=%s",
                              "GAP %s kind=%s :: %s"])
        import re
        volatile = re.findall(r"\b20\d{6}\b|\b20\d{2}-\d{2}-\d{2}\b"
                              r"|\bdwfrun-[0-9a-f]{6,}\b"
                              r"|\brun[# ]?\d{4,}\b", scaffold)
        results.append(_report(
            "v06", "deterministic block + scaffold free of volatile values",
            same and not volatile,
            "byte-identical; scaffold has no timestamp/run-id/counter",
            ["same=%s" % same, "volatile=%d" % len(volatile)]))

        # v07 usage faults named at their field.
        v7 = []
        for tag, call in (
                ("ask-empty", lambda: transform("", "s")),
                ("ask-nonstr", lambda: transform(3, "s")),
                ("stage-empty", lambda: transform("a", "")),
                ("stage-nonstr", lambda: transform("a", None)),
                ("ctx-nonstr", lambda: transform("a", "s", "x")),
                ("symptoms", lambda: transform("a", "s",
                                               {"symptoms": ["ok", 3]})),
                ("text", lambda: transform("a", "s", {"text": 7})),
                ("index", lambda: transform("a", "s", {"index": 5})),
        ):
            try:
                call()
                v7.append("%s:no-fault" % tag)
            except AskTransformUsageError:
                v7.append("%s:fault" % tag)
        ok07 = all(f.endswith(":fault") for f in v7) and len(v7) == 8
        results.append(_report("v07", "usage faults named", ok07,
                               "8/8 AskTransformUsageError", v7))

        # v08 registry face end-to-end: a fixture registry carrying this
        # file under ask_transform runs run(context) in-process
        # (trace source=script, transformed ask + block in the context).
        # The shipped registry.json is NOT touched (owned by the in-flight
        # rwf v0.1 build).
        _here = os.path.dirname(os.path.abspath(__file__))
        if _here not in sys.path:
            sys.path.insert(0, _here)
        import registry as reg_mod
        slots = {slot: [] for slot in reg_mod.PLUGIN_SLOTS}
        slots["ask_transform"] = [os.path.abspath(__file__)]
        fixture_registry = os.path.join(tmp, "fixture_registry.json")
        with open(fixture_registry, "w", encoding="ascii") as handle:
            json.dump({"kind": reg_mod.REGISTRY_KIND, "slots": slots},
                      handle, ensure_ascii=True, sort_keys=True)
        stage_ctx = {"ask": ask1, "stage": "st1", "index": fixture_path,
                     "wave_key": "rides-untouched"}
        stage = reg_mod.run_stage("ask_transform", context=stage_ctx,
                                  registry_path=fixture_registry)
        trace0 = stage.trace[0] if stage.trace else {}
        out_ask = stage.context.get("ask", "")
        ok08 = (stage.builtin is False
                and trace0.get("source") == "script"
                and trace0.get("changed") is True
                and out_ask.startswith(ask1)
                and BLOCK_MARK_BEGIN in out_ask
                and isinstance(stage.context.get("candidate_block"), dict)
                and stage.context.get("wave_key") == "rides-untouched")
        results.append(_report(
            "v08", "registry face end-to-end (run_stage ask_transform)",
            ok08,
            "trace source=script changed=true, ask transformed, extra key "
            "rides untouched",
            [str(trace0.get("source")), str(trace0.get("changed")),
             str(stage.context.get("wave_key"))]))

        # v09 HOOK face: ok path appends the block to the ask file; the
        # missing-file path is a red verdict (a value, not a raise).
        hook_ask = os.path.join(tmp, "hook_ask.txt")
        with open(hook_ask, "w", encoding="utf-8") as handle:
            handle.write(ask1)
        ctx_hook = {"seat.name": "s1", "phase.name": "P1",
                    "ask_path": hook_ask}
        out1 = HOOK(ctx_hook)
        with open(hook_ask, "r", encoding="utf-8") as handle:
            hook_text = handle.read()
        out2 = HOOK({"seat.name": "s1", "ask_path":
                     os.path.join(tmp, "no_such_ask.txt")})
        ok09 = (out1.get("verdict") == "ok"
                and hook_text.startswith(ask1)
                and BLOCK_MARK_BEGIN in hook_text
                and hook_text.endswith("\n")
                and out2.get("verdict") == "red"
                and "not a file" in out2.get("note", ""))
        results.append(_report("v09", "HOOK face ok + red paths", ok09,
                               "verdict ok with block appended; missing "
                               "file -> verdict red",
                               [str(out1), str(out2)]))

        # v10 spec-face registration form: a wave spec carrying this file
        # as a plugins.ask_transform script-path entry validates green
        # under engine/rwf_spec.py; a ghost path trips PH-C7-PLUGIN-ENTRY.
        engine_dir = os.path.dirname(_here)
        if engine_dir not in sys.path:
            sys.path.insert(0, engine_dir)
        import rwf_spec
        here = os.path.abspath(__file__)
        spec_ok = {
            "wave": {"id": "reg-check", "version": "1.0.0", "budget": 5,
                     "carrier": "builtin.std"},
            "shared": None,
            "phases": [{"name": "P", "seats": [{"name": "s1",
                        "ask_template": "Do the work."}],
                        "gates": [], "join": "all"}],
            "plugins": {"before_intake": [], "after_route": [],
                        "ask_transform": [here], "receipt_adjudicator": [],
                        "feedback_sink": []},
            "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                    "domain": "reg-check"},
            "holes": [],
        }
        reds_ok = rwf_spec.validate_spec(spec_ok)
        spec_ghost = json.loads(json.dumps(spec_ok))
        spec_ghost["plugins"]["ask_transform"] = [
            os.path.join(tmp, "ghost.py")]
        reds_ghost = rwf_spec.validate_spec(spec_ghost)
        ghost_hit = any(r.code == "PH-C7-PLUGIN-ENTRY" for r in reds_ghost)
        results.append(_report(
            "v10", "spec-face registration form (ask_transform script path)",
            not reds_ok and ghost_hit,
            "spec green with this file, PH-C7-PLUGIN-ENTRY on ghost",
            [r.line() for r in reds_ok]
            + [r.line() for r in reds_ghost]))

        # v11 real-source smoke (environment-gated): with the round-3
        # corpus index configured (env ROCWASH_ASK_TRANSFORM_INDEX) and
        # present, a real symptom must return a GREEN index-sourced block
        # within the cap; reported SKIP when unconfigured/absent.  The
        # in-repo atoms pin itself is exercised unconditionally (v11b).
        real_index = resolve_source(None, ENV_INDEX, DEFAULT_INDEX)
        if real_index and os.path.isfile(real_index):
            r11 = transform("CI \u53c8\u7ea2\u4e86, PR \u6392\u961f"
                            "\u9738\u673a\u4e0d\u52a8", "st1", {})
            b11 = r11["candidate_block"]
            names = [c["name"] for c in b11["candidates"]]
            kinds11 = {c["kind"] for c in b11["candidates"]}
            ok11 = (b11["status"] == "GREEN" and b11["source"] == "index"
                    and 1 <= len(names) <= MAX_CANDIDATES
                    and kinds11 <= set(KINDS))
            results.append(_report(
                "v11", "real round-3 corpus candidates", ok11,
                "GREEN, 1..8 candidates, kinds inside the closed set",
                [b11["status"], b11["source"], str(len(names)),
                 ",".join(names[:4])]))
        else:
            results.append(_report(
                "v11", "real round-3 corpus candidates", True,
                "SKIP: index unconfigured or absent on this machine",
                ["index not present: %s" % real_index]))

        # v11b the in-repo atoms pin: DEFAULT_ATOMS must exist in any
        # checkout and route a real atom id (the hosted-CI lane; the
        # skill_query 90fac64 lesson).  Absent pin = honest FAIL here.
        pin_ok = os.path.isfile(DEFAULT_ATOMS)
        if pin_ok:
            r11b = transform("CI \u53c8\u7ea2\u4e86", "st1",
                             {"index": os.path.join(tmp, "absent.json")})
            b11b = r11b["candidate_block"]
            pin_ok = (b11b["source"] == "routing-atoms"
                      and b11b["source_ref"] == DEFAULT_ATOMS
                      and os.path.getsize(DEFAULT_ATOMS) > 0)
            pin_got = ["source=%s" % b11b["source"],
                       "candidates=%d" % len(b11b["candidates"])]
        else:
            pin_got = ["atoms pin missing: %s" % DEFAULT_ATOMS]
        results.append(_report(
            "v11b", "in-repo routing-atoms pin serves a checkout", pin_ok,
            "repo pin exists, non-empty, sources routing-atoms", pin_got))

        # v12 registration fragment: strict three-key shape, slot/plugin
        # bind this face, the plugin path resolves from the plugins dir,
        # the fragment is ASCII.
        fragment_path = os.path.join(
            _here, "registry-fragments", "ask-transform.json")
        try:
            with open(fragment_path, "rb") as handle:
                frag_raw = handle.read()
            frag = json.loads(frag_raw.decode("utf-8"))
            frag_ok = (all(ord(ch) < 128 for ch in
                           frag_raw.decode("utf-8"))
                       and set(frag) == {"slot", "plugin", "note"}
                       and frag["slot"] == SLOT
                       and frag["plugin"] == "ask_transform.py"
                       and os.path.isfile(os.path.join(
                           _here, frag["plugin"]))
                       and "registry.json" in frag["note"]
                       and "v0.1" in frag["note"])
            frag_got = [frag.get("slot"), frag.get("plugin")]
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            frag_ok = False
            frag_got = ["fragment unreadable: %s" % exc]
        results.append(_report(
            "v12", "registration fragment face", frag_ok,
            "ASCII {slot, plugin, note} binding ask_transform.py; note "
            "names the rwf v0.1 registry.json merge",
            frag_got))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_OK if passed == total else RC_USAGE


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="candidate-injection plugin for the rwf ask_transform "
                    "slot: appends a mechanical CANDIDATE BLOCK to the seat "
                    "ask (zero LLM, pure index/atom lookup)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_tr = sub.add_parser("transform",
                          help="transform one ask file (prints the "
                               "canonical JSON result)")
    p_tr.add_argument("ask_file", help="path to the ask text file")
    p_tr.add_argument("--stage", required=True,
                      help="stage name (non-empty string)")
    p_tr.add_argument("--context", default=None,
                      help="path to a JSON object holding the transform "
                           "context (symptoms/keywords/text/index/atoms/cap)")
    p_tr.add_argument("--index", default=None,
                      help="unified corpus index override (default: env "
                           "%s; unset = honest index-unconfigured gap row, "
                           "the chain then falls to the routing atoms)"
                           % ENV_INDEX)
    p_tr.add_argument("--atoms", default=None,
                      help="routing atoms override (default: env %s, then "
                           "the md5-pinned in-repo copy "
                           "install/hooks/atoms/routing.jsonl)" % ENV_ATOMS)
    p_tr.add_argument("--cap", type=int, default=None,
                      help="candidate cap, 1..%d (default %d)"
                           % (MAX_CANDIDATES, MAX_CANDIDATES))
    p_tr.set_defaults(func=_cmd_transform)
    p_selftest = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector "
                         "passes")
    p_selftest.set_defaults(func=lambda _a: run_selftest())
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
