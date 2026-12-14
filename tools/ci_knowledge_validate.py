#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ci_knowledge_validate.py - knowledge-intake gate validator (schema
rocqwash-ci-knowledge-validate/1).

Purpose.  The gate every ci-knowledge.json update must pass before it may
  enter the tree.  Four check faces over pure data, fully decoupled from
  the query face (zero import, zero shared state; the only common contract
  is the frozen schema-tag literal "rocqwash-ci-knowledge/1"):
  (1) schema face - the knowledge file is a JSON object stamped
      rocqwash-ci-knowledge/1.  The canon is sectioned: knowledge items
      are the dicts anywhere inside its lists that carry an id shaped
      CI-K-<token> (pathology / precedents / taboos / calibration_canon /
      entries alike); ids are unique; a counts.total_items claim must
      match the declared id count.
  (2) anchor face - every item carries first-hand anchors, in either
      landed form: an array of {kind, value} with kind from the frozen
      vocabulary furnace (11-digit run number) / commit (7-40 lowercase
      hex) / date (8-digit calendar date), or an object surface whose
      furnace_runs / commits / dates arrays carry values in those same
      forms.  The ISO dash form "2026-12-13" is a named red - the
      taboo-20 word-face kin (furnace 49063764278 gate4 FAIL -> 0914145
      cleared).  An anchors surface with no anchor material at all (no
      structured values and no baseline/card prose) is red.
  (3) crosswalk face - every CI-K-* id mentioned anywhere in the S07 gate
      crosswalk (schema rocqwash-ci-gate-crosswalk/1) must resolve to a
      declared entry id, and so must every CI-K-* mention inside the canon
      itself; every item phase must sit in the phase vocabulary, resolved
      as: --phases axis file, else the canon's own vocab.phases, else the
      frozen PH0-PH7 fallback; item gate tokens must sit in the gate
      vocabulary: the canon's vocab.gates extended by the frozen
      S1-S4/gate1-7 tokens.
  (4) anchor-ledger face - every structured anchor value of every item
      must be attested somewhere in the ledger corpus (substring: cards
      cite anchors in prose); every CI-K-* mention in the ledger outside
      its own row-namespace fields (id / supersedes / superseded_by /
      id_pattern) must resolve to a declared canon id.
  Findings are data, never errors: a red finding travels in the report's
  ok=false while the exit stays 0 - only a file this tool cannot judge as
  the kind of file it claims to be (unreadable, non-JSON, wrong top shape,
  wrong schema tag, non-finite numbers) is bad input.

Interface.  `ci_knowledge_validate.py --knowledge P [--crosswalk P]
  [--phases P] [--anchor-ledger P] [--out P] | --selftest`.  Exactly one
  action per run: --knowledge (the gate) or --selftest.  --out receives
  the one-line schema-stamped report json and is written only on the rc 0
  path; stdout carries one schema-stamped json line per finding plus the
  [CI-KNOWLEDGE-VALIDATE] summary line.

Dependencies.  Python 3 standard library only; zero network; zero
  subprocess; pure functions over parsed json plus file IO at the edges.

Evidence.  --selftest on temporary fixtures carrying the real canonical
  anchors (furnace 49014783946, commit 9d3535c, date 20261213): the clean
  pass across all four faces with the report written and stamped; the
  anchor-form reds (ISO dash date, short furnace, non-hex commit, unknown
  kind, empty anchor array); the calendar-date reds; the phase-vocabulary
  red plus the axis-file override in list and key form (an unusable axis
  is rc 9); the dangling-reference reds (canonical mention, crosswalk
  reference, duplicate id); the ledger reds (unattested anchor, dangling
  ledger mention) and the rc 9 faces (corrupt line, absent file); the bad
  knowledge inputs each rc 9 leaving no --out bytes; the usage face; the
  finding-is-data hold (red findings keep the exit at 0); and the landed
  shapes: the sectioned canon (items under pathology/precedents with
  vocab.phases and vocab.gates in charge), the object anchor surface, the
  counts.total_items reconciliation, and the ledger row-namespace mask.

Exit-codes.  0 gate answered (findings are data, zero findings included);
  1 selftest red; 2 usage error; 9 missing or corrupt input.
"""
# Design notes (kept outside the five-field block: annotation-standard
# budget discipline):
#
# Findings are data (the gate answers; it does not fail)
#   The face family this tool joins fixes the exit contract: 0 means the
#   gate answered - red findings included.  Pass/fail travels in
#   report.ok, so a workflow step-zero consumer branches on the report as
#   data; the exit code only separates answered (0) from an unusable run
#   (1 selftest red / 2 usage / 9 bad input).
#
# Decoupling from the query face
#   Zero import of the query face and of every other seat's file; every
#   input rides the CLI.  The only shared contract is the frozen
#   schema-tag literal, duplicated at the top of this file the way each
#   face freezes its own tags.
#
# The canon is sectioned; items are read generically
#   The landed canon organizes knowledge under typed sections
#   (pathology / precedents / taboos / calibration_canon / entries), so
#   the gate collects items as "any dict inside any list whose id matches
#   CI-K-<token>" instead of pinning one section name - a future section
#   lands under the same gate with no validator edit.  Vocabularies
#   resolve with the axis file above the canon's own vocab.phases /
#   vocab.gates, above the frozen fallbacks.
#
# Tolerant reading of foreign shapes, strict reading of claimed schemas
#   The crosswalk's internal shape is its seat's to evolve, so the id
#   check scans every string in the tree: an id-shaped token anywhere is
#   a reference and must resolve.  But a file whose schema tag claims the
#   frozen crosswalk vocabulary and does not carry it is bad input
#   (rc 9): the tag is the claim, and the claim is checked.
#
# The ledger row namespace is not a reference space
#   Anchor-ledger rows mint their own ids (CI-K-FURNACE-NN, supersedes
#   chains, id_pattern declarations), so the reverse mention check masks
#   those fields; a CI-K-* token in a ledger prose field is still a
#   reference and must resolve in the canon.  Attestation reads numbers
#   too: the landed ledger stores furnace run numbers as json integers.
#
# The CI-K- namespace is the canon's namespace
#   Any CI-K-* token in any judged file names an entry; that is what the
#   prefix is for.  Prose and paths therefore must not mint CI-K-* tokens
#   that are not declared entry ids - the gate reports them as dangling.

import argparse
import datetime
import json
import math
import os
import re
import shutil
import sys
import tempfile

TOOL = "ci_knowledge_validate"
SCHEMA = "rocqwash-ci-knowledge-validate/1"
KNOWLEDGE_SCHEMA = "rocqwash-ci-knowledge/1"
CROSSWALK_SCHEMA = "rocqwash-ci-gate-crosswalk/1"
SELFTEST_MARK = "CI-KNOWLEDGE-VALIDATE SELFTEST PASS"

ANCHOR_KINDS = ("furnace", "commit", "date")
FURNACE_OBJECT_KEYS = ("furnace_runs",)
COMMIT_OBJECT_KEYS = ("commits",)
DATE_OBJECT_KEYS = ("dates", "date")
DEFAULT_PHASES = ("PH0", "PH1", "PH2", "PH3", "PH4", "PH5", "PH6", "PH7")
SEVERITIES = ("red", "warn")
CHECKS = ("schema", "anchor", "phase", "gate", "ref", "crosswalk", "ledger",
          "counts")
GATE_TOKENS = ("S1", "S2", "S3", "S4",
               "gate1", "gate2", "gate3", "gate4",
               "gate5", "gate6", "gate7")
ITEM_KNOWN = ("id", "name", "symptom", "law", "fix", "refs", "ref", "gate",
              "gates", "phase", "phases", "anchors", "sources", "card",
              "line")
LEDGER_SELF_KEYS = ("id", "supersedes", "superseded_by", "id_pattern")

EXIT_OK = 0
EXIT_SELFTEST = 1
EXIT_USAGE = 2
EXIT_INPUT = 9

ID_RE = re.compile(r"^CI-K-[A-Za-z0-9._-]+$")
ID_SCAN = re.compile(r"CI-K-[A-Za-z0-9._-]+")
FURNACE_RE = re.compile(r"^[0-9]{11}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")
DATE_RE = re.compile(r"^[0-9]{8}$")
ISO_DASH_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


class InputError(Exception):
    """Raised on an input face this tool cannot judge; callers exit 9."""


def canon(obj):
    """Canonical compact json (sorted keys) - the deterministic line text."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def abspath(path):
    """Absolute path for report faces (deterministic point of view)."""
    return os.path.abspath(path)


def read_json(path, what):
    """Read one json document; every failure is loud (rc 9)."""
    if not os.path.isfile(path):
        raise InputError("%s not found: %s" % (what, abspath(path)))
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        raise InputError("%s unreadable or not JSON (%s): %s"
                         % (what, exc, abspath(path)))


def check_finite(node, path):
    """Every number in a judged document must be finite (NaN is not data)."""
    if isinstance(node, bool):
        return
    if isinstance(node, float) and not math.isfinite(node):
        raise InputError("non-finite number at %s" % path)
    if isinstance(node, dict):
        for key, value in node.items():
            check_finite(value, "%s.%s" % (path, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            check_finite(value, "%s[%d]" % (path, index))


def all_strings(node):
    """Every string in a parsed json tree (keys included), document order."""
    if isinstance(node, str):
        return [node]
    parts = []
    if isinstance(node, dict):
        for key, value in node.items():
            parts.extend(all_strings(key))
            parts.extend(all_strings(value))
    elif isinstance(node, list):
        for value in node:
            parts.extend(all_strings(value))
    return parts


def numeric_strings(node):
    """Every number of a parsed json tree as text (booleans excluded) -
    the landed anchor ledger stores furnace run numbers as json integers,
    and attestation reads them."""
    parts = []
    if isinstance(node, bool):
        return parts
    if isinstance(node, int):
        return [str(node)]
    if isinstance(node, float) and math.isfinite(node):
        return [str(node)]
    if isinstance(node, dict):
        for value in node.values():
            parts.extend(numeric_strings(value))
    elif isinstance(node, list):
        for value in node:
            parts.extend(numeric_strings(value))
    return parts


def masked_strings(node, masked_keys):
    """Strings of a tree, skipping values under masked keys - the ledger
    row namespace lives in those fields and is not a reference space."""
    parts = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key in masked_keys:
                continue
            parts.extend(masked_strings(key, masked_keys))
            parts.extend(masked_strings(value, masked_keys))
    elif isinstance(node, list):
        for value in node:
            parts.extend(masked_strings(value, masked_keys))
    elif isinstance(node, str):
        parts.append(node)
    return parts


def id_mentions_from(strings):
    """Every CI-K-* token occurring in the given strings, sorted unique."""
    found = set()
    for text in strings:
        found.update(ID_SCAN.findall(text))
    return sorted(found)


def id_mentions(node):
    """Every CI-K-* token occurring anywhere in a json tree, sorted unique."""
    return id_mentions_from(all_strings(node))


def knowledge_items(doc):
    """Knowledge items: every dict inside any list of the canon whose id
    matches CI-K-<token> (the doc root itself is never an item)."""
    items = []

    def walk(node):
        if isinstance(node, list):
            for child in node:
                if isinstance(child, dict):
                    value = child.get("id")
                    if isinstance(value, str) and ID_RE.match(value):
                        items.append(child)
                walk(child)
        elif isinstance(node, dict):
            for child in node.values():
                walk(child)

    walk(doc)
    return items


def declared_id_set(doc):
    """Every CI-K-* id declared by an id field anywhere below the root."""
    ids = set()
    for item in knowledge_items(doc):
        ids.add(item.get("id"))
    return ids


def string_vocab(value):
    """A declared vocabulary: a non-empty list of non-empty strings, or
    None when the face does not carry one."""
    if (isinstance(value, list) and value
            and all(isinstance(token, str) and token.strip()
                    for token in value)):
        return tuple(dict.fromkeys(value))
    return None


def resolve_phases(doc, axis_path):
    """Phase vocabulary: --phases axis file, else the canon's own
    vocab.phases, else the frozen PH0-PH7 fallback."""
    if axis_path:
        return load_phase_axis(axis_path)
    vocab = doc.get("vocab")
    if isinstance(vocab, dict):
        phases = string_vocab(vocab.get("phases"))
        if phases:
            return phases
    return DEFAULT_PHASES


def resolve_gate_vocab(doc):
    """Gate vocabulary: the canon's vocab.gates extended by the frozen
    S1-S4/gate1-7 tokens; the frozen tokens alone without a canon vocab."""
    tokens = list(GATE_TOKENS)
    vocab = doc.get("vocab")
    if isinstance(vocab, dict):
        declared = string_vocab(vocab.get("gates"))
        if declared:
            tokens.extend(declared)
    return tuple(dict.fromkeys(tokens))


def load_phase_axis(path):
    """Read the phase-axis vocabulary; the axis wins over every fallback.
    Accepted shapes: a non-empty array of non-empty strings, an object
    carrying a "phases" array of the same, or a plain object (no schema
    tag) whose keys are the vocabulary.  Anything else is rc 9."""
    data = read_json(path, "phase axis")
    vocab = None
    if isinstance(data, list):
        vocab = data
    elif isinstance(data, dict):
        phases_value = data.get("phases")
        if isinstance(phases_value, list):
            vocab = phases_value
        elif "schema" not in data:
            vocab = list(data.keys())
    if (not isinstance(vocab, list) or not vocab
            or not all(isinstance(token, str) and token.strip()
                       for token in vocab)):
        raise InputError(
            "phase axis must expose a vocabulary (a non-empty array of "
            "strings, a {\"phases\": [...]} object, or plain object keys):"
            " %s" % abspath(path))
    return tuple(dict.fromkeys(vocab))


def load_knowledge(path):
    """Read and shape-check the knowledge canon; every failure is rc 9."""
    doc = read_json(path, "knowledge file")
    if not isinstance(doc, dict):
        raise InputError("knowledge file must hold a JSON object: %s"
                         % abspath(path))
    if doc.get("schema") != KNOWLEDGE_SCHEMA:
        raise InputError("knowledge schema tag must be %s, got %r: %s"
                         % (KNOWLEDGE_SCHEMA, doc.get("schema"),
                            abspath(path)))
    if "entries" in doc and not isinstance(doc["entries"], list):
        raise InputError("knowledge entries, when present, must be an"
                         " array: %s" % abspath(path))
    check_finite(doc, "knowledge")
    return doc


def load_crosswalk(path):
    """Read and shape-check the gate crosswalk; every failure is rc 9."""
    doc = read_json(path, "crosswalk file")
    if not isinstance(doc, dict):
        raise InputError("crosswalk file must hold a JSON object: %s"
                         % abspath(path))
    if doc.get("schema") != CROSSWALK_SCHEMA:
        raise InputError("crosswalk schema tag must be %s, got %r: %s"
                         % (CROSSWALK_SCHEMA, doc.get("schema"),
                            abspath(path)))
    check_finite(doc, "crosswalk")
    return doc


def load_anchor_ledger(path):
    """Parse the anchor ledger (one json object per line); loud on damage."""
    if not os.path.isfile(path):
        raise InputError("anchor ledger not found: %s" % abspath(path))
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as exc:
        raise InputError("anchor ledger unreadable (%s): %s"
                         % (exc, abspath(path)))
    rows = []
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as exc:
            raise InputError("anchor ledger line %d is not valid JSON (%s):"
                             " %s" % (lineno, exc, abspath(path)))
        if not isinstance(row, dict):
            raise InputError("anchor ledger line %d is not a JSON object:"
                             " %s" % (lineno, abspath(path)))
        rows.append(row)
    return rows


def finding(check, severity, entry, detail):
    """One gate finding; a finding is data the report carries, not an error."""
    return {"check": check, "severity": severity, "entry": entry,
            "detail": detail}


def valid_eight_digit_date(text):
    """True when text parses as a real calendar date in the 8-digit form."""
    try:
        datetime.datetime.strptime(text, "%Y%m%d")
    except ValueError:
        return False
    return True


def check_date_value(label, where, value, findings):
    """Date anchor form: the ISO dash shape is the named taboo-20 red; the
    8-digit shape must be a real calendar date."""
    if ISO_DASH_DATE_RE.match(value):
        findings.append(finding(
            "anchor", "red", label,
            "%s date %r is the ISO dash form - forbidden word face"
            " (furnace 49063764278); use the 8-digit form 20261213"
            % (where, value)))
    elif not DATE_RE.match(value) or not valid_eight_digit_date(value):
        findings.append(finding(
            "anchor", "red", label,
            "%s date %r is not a real 8-digit calendar date"
            % (where, value)))


def check_anchor_list(label, anchors, findings):
    """Array anchor face: {kind, value} against the frozen vocabulary."""
    for index, anchor in enumerate(anchors):
        where = "anchors[%d]" % index
        if not isinstance(anchor, dict):
            findings.append(finding("anchor", "red", label,
                                    "%s is not a JSON object" % where))
            continue
        kind = anchor.get("kind")
        value = anchor.get("value")
        if kind not in ANCHOR_KINDS:
            findings.append(finding(
                "anchor", "red", label,
                "%s kind %r outside the frozen vocabulary %s"
                % (where, kind, "|".join(ANCHOR_KINDS))))
            continue
        if not isinstance(value, str) or not value.strip():
            findings.append(finding(
                "anchor", "red", label,
                "%s needs a non-empty string value, got %r" % (where, value)))
            continue
        if kind == "furnace":
            if not FURNACE_RE.match(value):
                findings.append(finding(
                    "anchor", "red", label,
                    "%s furnace %r is not an 11-digit run number"
                    % (where, value)))
        elif kind == "commit":
            if not COMMIT_RE.match(value):
                findings.append(finding(
                    "anchor", "red", label,
                    "%s commit %r is not 7-40 lowercase hex"
                    % (where, value)))
        else:  # kind == "date"
            check_date_value(label, where, value, findings)


def check_anchor_surface(label, anchors, findings):
    """Anchor face over both landed forms: the {kind, value} array and the
    object surface (furnace_runs / commits / dates arrays over the same
    frozen value forms, baseline/card prose as first-hand material)."""
    if isinstance(anchors, list):
        if not anchors:
            findings.append(finding(
                "anchor", "red", label,
                "anchors array is empty - knowledge data carries first-hand"
                " anchors"))
        else:
            check_anchor_list(label, anchors, findings)
        return
    if isinstance(anchors, dict):
        has_material = False
        checks = [(FURNACE_RE, "is not an 11-digit run number",
                   FURNACE_OBJECT_KEYS),
                  (COMMIT_RE, "is not 7-40 lowercase hex",
                   COMMIT_OBJECT_KEYS)]
        for pattern, wording, keys in checks:
            for key in keys:
                values = anchors.get(key)
                if values is None:
                    continue
                if not isinstance(values, list) \
                        or not all(isinstance(v, str) for v in values):
                    findings.append(finding(
                        "anchor", "red", label,
                        "anchors.%s must be an array of strings, got %r"
                        % (key, values)))
                    continue
                for index, value in enumerate(values):
                    if not pattern.match(value):
                        findings.append(finding(
                            "anchor", "red", label,
                            "anchors.%s[%d] %r %s"
                            % (key, index, value, wording)))
                    else:
                        has_material = True
        for key in DATE_OBJECT_KEYS:
            values = anchors.get(key)
            if values is None:
                continue
            if not isinstance(values, list) \
                    or not all(isinstance(v, str) for v in values):
                findings.append(finding(
                    "anchor", "red", label,
                    "anchors.%s must be an array of strings, got %r"
                    % (key, values)))
                continue
            for index, value in enumerate(values):
                has_material_before = has_material
                check_date_value(label, "anchors.%s[%d]" % (key, index),
                                 value, findings)
                if has_material_before == has_material \
                        and DATE_RE.match(value) \
                        and not ISO_DASH_DATE_RE.match(value):
                    has_material = True
        if not has_material:
            prose_ok = any(isinstance(anchors.get(key), str)
                           and anchors.get(key).strip()
                           for key in ("baseline", "card"))
            if not prose_ok:
                findings.append(finding(
                    "anchor", "red", label,
                    "anchors carry no first-hand anchor material"
                    " (furnace_runs/commits/dates all empty and no"
                    " baseline/card prose)"))
        return
    findings.append(finding(
        "anchor", "red", label,
        "anchors must be an array of {kind, value} or an object surface,"
        " got %r" % (anchors,)))


def item_anchor_values(item):
    """Structured anchor values of one item, both landed forms, as
    (where, value) pairs - the attestation surface."""
    values = []
    anchors = item.get("anchors")
    if isinstance(anchors, list):
        for index, anchor in enumerate(anchors):
            if isinstance(anchor, dict) \
                    and isinstance(anchor.get("value"), str):
                values.append(("anchors[%d]" % index, anchor["value"]))
    elif isinstance(anchors, dict):
        for key in FURNACE_OBJECT_KEYS + COMMIT_OBJECT_KEYS \
                + DATE_OBJECT_KEYS:
            vals = anchors.get(key)
            if isinstance(vals, list):
                for index, value in enumerate(vals):
                    if isinstance(value, str):
                        values.append(("%s[%d]" % (key, index), value))
    return values


def validate_items(doc, phases, gate_vocab, findings):
    """Schema + anchor + phase + gate-token faces over every item."""
    items = knowledge_items(doc)
    seen = {}
    for item in items:
        entry_id = item.get("id")
        label = entry_id
        for token in [item.get("phase")] if isinstance(item.get("phase"),
                                                       str) else []:
            if token not in phases:
                findings.append(finding(
                    "phase", "red", label,
                    "phase %r outside the vocabulary %s"
                    % (token, "|".join(phases))))
        extra_phases = item.get("phases")
        if "phases" in item:
            if (not isinstance(extra_phases, list) or not extra_phases
                    or not all(isinstance(t, str) and t.strip()
                               for t in extra_phases)):
                findings.append(finding(
                    "phase", "red", label,
                    "phases must be a non-empty array of strings, got %r"
                    % (extra_phases,)))
            else:
                for token in extra_phases:
                    if token not in phases:
                        findings.append(finding(
                            "phase", "red", label,
                            "phase %r outside the vocabulary %s"
                            % (token, "|".join(phases))))
        if "phase" not in item and "phases" not in item:
            findings.append(finding(
                "phase", "red", label,
                "item carries no phase (needs phase or phases)"))
        for field, value in (("gate", item.get("gate")),
                             ("gates", item.get("gates"))):
            if field not in item:
                continue
            tokens = [value] if isinstance(value, str) \
                else (value if isinstance(value, list) else None)
            if tokens is None or not all(isinstance(t, str) for t in tokens):
                findings.append(finding(
                    "gate", "red", label,
                    "%s must be a string or an array of strings, got %r"
                    % (field, value)))
                continue
            for token in tokens:
                if token not in gate_vocab:
                    findings.append(finding(
                        "gate", "red", label,
                        "gate token %r outside %s"
                        % (token, "|".join(gate_vocab))))
        if "anchors" not in item:
            findings.append(finding(
                "schema", "red", label,
                "item carries no anchors - knowledge data carries"
                " first-hand anchors"))
        else:
            check_anchor_surface(label, item["anchors"], findings)
        unknown = sorted(str(key) for key in item if key not in ITEM_KNOWN)
        if unknown:
            findings.append(finding(
                "schema", "warn", label,
                "item carries field(s) outside the known contract: %s"
                % ", ".join(unknown)))
        seen.setdefault(entry_id, []).append(1)
    for entry_id in sorted(seen):
        if len(seen[entry_id]) > 1:
            findings.append(finding(
                "schema", "red", entry_id,
                "duplicate entry id (%d items declare it)"
                % len(seen[entry_id])))
    return items


def validate_counts(doc, item_count, findings):
    """A counts.total_items claim must match the declared id count."""
    counts = doc.get("counts")
    if not isinstance(counts, dict) or "total_items" not in counts:
        return
    claimed = counts.get("total_items")
    if isinstance(claimed, bool) or not isinstance(claimed, int):
        findings.append(finding(
            "counts", "red", "-",
            "counts.total_items must be an integer, got %r" % (claimed,)))
    elif claimed != item_count:
        findings.append(finding(
            "counts", "red", "-",
            "counts.total_items=%r but the canon declares %d CI-K ids"
            % (claimed, item_count)))


def validate_canon_mentions(doc, findings):
    """Every CI-K-* mention inside the canon must resolve to a declared id."""
    ids = declared_id_set(doc)
    for token in id_mentions(doc):
        if token not in ids:
            findings.append(finding(
                "ref", "red", "-",
                "canonical mentions %s with no declared entry" % token))


def validate_crosswalk(xw, ids, findings):
    """Crosswalk face: every CI-K-* reference must resolve in the canon."""
    for token in id_mentions(xw):
        if token not in ids:
            findings.append(finding(
                "crosswalk", "red", "-",
                "crosswalk references %s with no declared entry" % token))


def validate_ledger(rows, doc, findings):
    """Anchor-ledger face, both directions: every structured anchor value
    attested somewhere in the ledger corpus (substring - cards cite
    anchors in prose), and every CI-K-* mention outside the ledger's own
    row-namespace fields resolved in the canon."""
    corpus = "\n".join(all_strings(rows) + numeric_strings(rows))
    ids = declared_id_set(doc)
    for item in knowledge_items(doc):
        for where, value in item_anchor_values(item):
            if value not in corpus:
                findings.append(finding(
                    "ledger", "red", item.get("id"),
                    "%s anchor %r not attested in the anchor ledger"
                    % (where, value)))
    for token in id_mentions_from(masked_strings(rows, LEDGER_SELF_KEYS)):
        if token not in ids:
            findings.append(finding(
                "ledger", "red", "-",
                "anchor ledger mentions %s with no declared entry" % token))


def run(args, out):
    """Command body split out for the selftest's in-process vectors."""
    findings = []
    doc = load_knowledge(args.knowledge)
    phases = resolve_phases(doc, args.phases)
    gate_vocab = resolve_gate_vocab(doc)
    items = validate_items(doc, phases, gate_vocab, findings)
    validate_counts(doc, len(items), findings)
    validate_canon_mentions(doc, findings)
    ids = declared_id_set(doc)
    if args.crosswalk:
        validate_crosswalk(load_crosswalk(args.crosswalk), ids, findings)
    if args.anchor_ledger:
        validate_ledger(load_anchor_ledger(args.anchor_ledger), doc,
                        findings)
    findings.sort(key=lambda item: (item["check"], item["severity"],
                                    item["entry"], item["detail"]))
    reds = sum(1 for item in findings if item["severity"] == "red")
    warns = len(findings) - reds
    report = {
        "schema": SCHEMA,
        "tool": TOOL,
        "knowledge": abspath(args.knowledge),
        "crosswalk": abspath(args.crosswalk) if args.crosswalk else None,
        "phases_axis": abspath(args.phases) if args.phases else None,
        "anchor_ledger":
            abspath(args.anchor_ledger) if args.anchor_ledger else None,
        "phase_vocabulary": list(phases),
        "gate_vocabulary": list(gate_vocab),
        "counts": {"items": len(items), "findings": len(findings),
                   "red": reds, "warn": warns},
        "ok": reds == 0,
        "findings": findings,
    }
    for item in findings:
        line = dict(item)
        line["schema"] = SCHEMA
        line["tool"] = TOOL
        out.write(canon(line) + "\n")
    out.write("[CI-KNOWLEDGE-VALIDATE] items=%d red=%d warn=%d ok=%s"
              " knowledge=%s\n"
              % (len(items), reds, warns, str(reds == 0).lower(),
                 abspath(args.knowledge)))
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(canon(report) + "\n")
    return EXIT_OK


class Streams:
    """stdout/stderr indirection so the selftest can capture in-process."""

    def __init__(self, stdout=None, stderr=None):
        self.stdout = stdout if stdout is not None else sys.stdout
        self.stderr = stderr if stderr is not None else sys.stderr

    def write(self, text):
        self.stdout.write(text)


def _selftest_vector(argv):
    """Run one CLI vector in-process; returns (rc, stdout text, stderr text).

    Vectors go through main() (the ledger-face discipline), so the usage
    gate is exercised exactly like a real command line.
    """
    import io as io_module
    buf_out = io_module.StringIO()
    buf_err = io_module.StringIO()
    saved = (sys.stdout, sys.stderr)
    sys.stdout, sys.stderr = buf_out, buf_err
    try:
        rc = main(argv)
    except SystemExit as exc:  # usage errors raised by parser.error
        rc = exc.code if isinstance(exc.code, int) else EXIT_USAGE
    finally:
        sys.stdout, sys.stderr = saved
    return rc, buf_out.getvalue(), buf_err.getvalue()


def _write_json(path, payload):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle)


def _write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _json_lines(out):
    """Parse the schema-stamped finding lines from captured stdout."""
    rows = []
    for line in out.splitlines():
        if line.startswith("{"):
            rows.append(json.loads(line))
    return rows


GOOD_ENTRY = {
    "id": "CI-K-DEPPRECHECK-CLOSURE",
    "symptom": "CI coqdep dependency precheck kills the run at step one "
               "when a pushed batch omits dependency file bodies",
    "phase": "PH0",
    "gates": ["S2", "gate1"],
    "fix": "local recursive Require-closure walkthrough before push",
    "sources": [{"path": "D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md",
                 "lines": "L28-31"}],
    "anchors": [
        {"kind": "furnace", "value": "49014783946"},
        {"kind": "commit", "value": "9d3535c"},
        {"kind": "date", "value": "20261213"},
    ],
}
GOOD_CROSSWALK = {
    "schema": CROSSWALK_SCHEMA,
    "generated": "20261213",
    "rows": [{"gate": "gate1", "ref": "CI-K-DEPPRECHECK-CLOSURE"}],
}
GOOD_LEDGER_ROW = {
    "id": "ANCHOR-49014783946",
    "note": "furnace 49014783946 DEP-PRECHECK killed at step one; landing "
            "commit 9d3535c dated 20261213",
    "entry": "CI-K-DEPPRECHECK-CLOSURE",
}
# The landed canon shape: typed sections, object anchor surfaces, the
# vocabularies in charge (S01 canon + S13 axis as vocab.phases).
PATHOLOGY_ITEM = {
    "id": "CI-K-P01",
    "name": "plain-rewrite bites a Qeq lemma",
    "symptom": ["plain rewrite H searches the delta-expanded Z subterm"],
    "fix": "setoid_rewrite over the setoid; or unfold to plain Z lia",
    "gate": "BUILD",
    "phase": "PH02",
    "anchors": {"furnace_runs": ["49014783946"], "commits": ["9d3535c"],
                "baseline": "0914145/run 49064485420",
                "card": "D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY"
                        "-20261211.md", "line": 16},
}
PRECEDENT_ITEM = {
    "id": "CI-K-J01",
    "name": "gate1 poison-token import-face law",
    "law": "Lra drags the classical reals in; Lqa is the Q-layer source",
    "gate": "CERT",
    "phase": "PH03",
    "refs": ["furnace 48748313199 gate1 HIT, prose only"],
    "anchors": {"furnace_runs": ["48748313199"], "commits": ["bfdcefd"]},
}
SECTIONED_DOC = {
    "schema": KNOWLEDGE_SCHEMA,
    "generated": "20261213",
    "pathology": [PATHOLOGY_ITEM],
    "precedents": [PRECEDENT_ITEM],
    "vocab": {"phases": ["PH01", "PH02", "PH03", "PH04"],
              "gates": ["gate1", "BUILD", "CERT"]},
    "counts": {"pathology": 1, "precedents": 1, "total_items": 2},
}


def selftest():
    """Temporary-fixture vectors; prints the single-line mark, 0 on green."""
    fails = []
    tmp = tempfile.mkdtemp(prefix="ci_kn_val_selftest_")
    try:
        work = os.path.join(tmp, "work")
        os.makedirs(work, exist_ok=True)
        out_path = os.path.join(work, "report.json")

        def entry(**over):
            base = json.loads(json.dumps(GOOD_ENTRY))
            base.update(over)
            return base

        def write_json(name, payload):
            path = os.path.join(work, name)
            _write_json(path, payload)
            return path

        def write_doc(name, entries):
            return write_json(name, {"schema": KNOWLEDGE_SCHEMA,
                                     "generated": "20261213",
                                     "entries": entries})

        def red_checks(out):
            return [row for row in _json_lines(out)
                    if row.get("severity") == "red"]

        # V1 clean pass across all four faces (entries form): rc 0, ok=true,
        # report written with the schema stamp and the frozen fallbacks.
        doc_path = write_doc("good_knowledge.json", [entry()])
        xw_path = write_json("good_crosswalk.json", GOOD_CROSSWALK)
        ledger_path = os.path.join(work, "anchor-ledger.jsonl")
        _write_text(ledger_path, canon(GOOD_LEDGER_ROW) + "\n")
        rc, out, _ = _selftest_vector(
            ["--knowledge", doc_path, "--crosswalk", xw_path,
             "--anchor-ledger", ledger_path, "--out", out_path])
        report = None
        try:
            with open(out_path, "r", encoding="utf-8") as handle:
                report = json.load(handle)
        except (OSError, ValueError):
            pass
        if rc != 0 or not isinstance(report, dict):
            fails.append("V1 clean pass should rc=0 with a written report"
                         " (rc=%d)" % rc)
        else:
            if report.get("schema") != SCHEMA:
                fails.append("V1 report schema stamp wrong: %r"
                             % report.get("schema"))
            if report.get("ok") is not True \
                    or report.get("counts", {}).get("red") != 0:
                fails.append("V1 clean pass should be ok=true zero red:"
                             " %s" % canon(report.get("counts")))
            if report.get("counts", {}).get("items") != 1:
                fails.append("V1 should count 1 item: %s"
                             % canon(report.get("counts")))
            if report.get("phase_vocabulary") != list(DEFAULT_PHASES):
                fails.append("V1 fallback should be the frozen PH0-PH7"
                             " tuple: %r" % report.get("phase_vocabulary"))

        # V2 anchor-form reds are data: rc stays 0, ok=false travels in
        # the summary; each malformed shape is named.
        bad_anchors = entry(id="CI-K-ANCHOR-FORMS", anchors=[
            {"kind": "date", "value": "2026-12-13"},
            {"kind": "furnace", "value": "4901478394"},
            {"kind": "commit", "value": "0914145Z"},
            {"kind": "verdict", "value": "dwfq-fc16c3f9-1"},
        ])
        no_anchors = entry(id="CI-K-NOANCHORS", anchors=[])
        doc2 = write_doc("anchor_reds.json", [bad_anchors, no_anchors])
        rc, out, _ = _selftest_vector(["--knowledge", doc2])
        anchor_reds = [row for row in red_checks(out)
                       if row.get("check") == "anchor"]
        detail_join = " | ".join(row.get("detail", "")
                                 for row in anchor_reds)
        if rc != 0:
            fails.append("V2 findings must stay rc=0 (findings are data)"
                         " (rc=%d)" % rc)
        if "ok=false" not in out or "red=5" not in out:
            fails.append("V2 summary should say ok=false red=5 (out=%r)"
                         % out)
        if len(anchor_reds) != 5:
            fails.append("V2 should carry 5 anchor reds, has %d (%s)"
                         % (len(anchor_reds), detail_join))
        for needle in ("ISO dash", "49063764278", "11-digit",
                       "lowercase hex", "frozen vocabulary",
                       "anchors array is empty"):
            if needle not in detail_join:
                fails.append("V2 anchor reds should name %r: %s"
                             % (needle, detail_join))

        # V3 phase vocabulary: PH9 is red on the frozen fallback; the axis
        # file (list form and key form) overrides; an unusable axis rc 9.
        ph_entry = entry(id="CI-K-PHASE-AXIS", phase="PH9")
        doc3 = write_doc("phase_axis.json", [ph_entry])
        rc, out, _ = _selftest_vector(["--knowledge", doc3])
        if rc != 0 or len([row for row in red_checks(out)
                           if row.get("check") == "phase"]) != 1 \
                or "outside the vocabulary" not in out:
            fails.append("V3 PH9 should be one phase red on the fallback"
                         " (rc=%d out=%r)" % (rc, out))
        axis_list = write_json("axis_list.json", ["PH0", "PH9"])
        rc, out, _ = _selftest_vector(
            ["--knowledge", doc3, "--phases", axis_list])
        if rc != 0 or red_checks(out):
            fails.append("V3 axis list form should admit PH9 rc=0"
                         " (rc=%d out=%r)" % (rc, out))
        axis_keys = write_json("axis_keys.json",
                               {"PH0": "intake", "PH9": "future"})
        rc, out, _ = _selftest_vector(
            ["--knowledge", doc3, "--phases", axis_keys])
        if rc != 0 or red_checks(out):
            fails.append("V3 axis key form should admit PH9 rc=0"
                         " (rc=%d out=%r)" % (rc, out))
        axis_bad = write_json("axis_bad.json", {"schema": "x"})
        rc, _, _ = _selftest_vector(
            ["--knowledge", doc3, "--phases", axis_bad])
        if rc != EXIT_INPUT:
            fails.append("V3 schema-stamped axis without phases should"
                         " rc=9 (rc=%d)" % rc)

        # V4 reference integrity: a dangling canonical mention, a dangling
        # crosswalk reference, and a duplicate id are three named reds.
        ghost_xw = write_json("ghost_crosswalk.json", {
            "schema": CROSSWALK_SCHEMA, "rows": [
                {"gate": "gate4", "ref": "CI-K-GHOST"}]})
        doc4 = write_doc("ref_reds.json", [
            entry(id="CI-K-DUP", symptom="first"),
            entry(id="CI-K-DUP", symptom="second, see CI-K-GHOST"),
        ])
        rc, out, _ = _selftest_vector(
            ["--knowledge", doc4, "--crosswalk", ghost_xw])
        reds4 = red_checks(out)
        kinds4 = sorted(row.get("check") for row in reds4)
        if rc != 0 or kinds4 != ["crosswalk", "ref", "schema"]:
            fails.append("V4 should carry exactly crosswalk/ref/schema"
                         " reds (rc=%d kinds=%s)" % (rc, kinds4))
        if not any("CI-K-GHOST" in row.get("detail", "")
                   for row in reds4) \
                or not any("duplicate entry id" in row.get("detail", "")
                           for row in reds4):
            fails.append("V4 reds should name the ghost and the dup: %s"
                         % canon(reds4))

        # V5 ledger face: an unattested anchor and a dangling ledger
        # mention are reds; a corrupt or absent ledger is rc 9.
        partial = os.path.join(work, "partial-ledger.jsonl")
        _write_text(partial, canon({
            "id": "ANCHOR-PARTIAL",
            "note": "landing commit 9d3535c at furnace 49014783946; see"
                    " CI-K-GHOST",
        }) + "\n")
        rc, out, _ = _selftest_vector(
            ["--knowledge", doc_path, "--anchor-ledger", partial])
        ledger_reds = [row for row in red_checks(out)
                       if row.get("check") == "ledger"]
        if rc != 0 or len(ledger_reds) != 2 \
                or not any("not attested" in row.get("detail", "")
                           for row in ledger_reds) \
                or not any("CI-K-GHOST" in row.get("detail", "")
                           for row in ledger_reds):
            fails.append("V5 should carry unattested + dangling ledger"
                         " reds (rc=%d out=%r)" % (rc, out))
        corrupt = os.path.join(work, "corrupt-ledger.jsonl")
        _write_text(corrupt, canon(GOOD_LEDGER_ROW) + "\nnot-json{\n")
        fresh = os.path.join(work, "never-written.json")
        rc, _, _ = _selftest_vector(
            ["--knowledge", doc_path, "--anchor-ledger", corrupt,
             "--out", fresh])
        if rc != EXIT_INPUT or os.path.exists(fresh):
            fails.append("V5 corrupt ledger should rc=9 and write no"
                         " --out (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--knowledge", doc_path, "--anchor-ledger",
             os.path.join(work, "absent-ledger.jsonl")])
        if rc != EXIT_INPUT:
            fails.append("V5 absent ledger should rc=9 (rc=%d)" % rc)

        # V6 bad knowledge inputs: each rc 9, none writes --out.
        not_json = os.path.join(work, "not_json.json")
        _write_text(not_json, "not-json{")
        array_top = os.path.join(work, "array_top.json")
        _write_text(array_top, "[]")
        wrong_schema = os.path.join(work, "wrong_schema.json")
        _write_json(wrong_schema,
                    {"schema": "rocqwash-prm-route/1", "entries": []})
        bad_cases = [
            ("absent", os.path.join(work, "no-such-knowledge.json")),
            ("not-json", not_json),
            ("array-top", array_top),
            ("wrong-schema", wrong_schema),
        ]
        for name, path in bad_cases:
            rc, _, _ = _selftest_vector(
                ["--knowledge", path, "--out", fresh])
            if rc != EXIT_INPUT or os.path.exists(fresh):
                fails.append("V6 %s should rc=9 and write no --out"
                             " (rc=%d)" % (name, rc))

        # V7 usage face: missing action or mixed action is rc 2.
        rc, _, _ = _selftest_vector([])
        if rc != EXIT_USAGE:
            fails.append("V7 no action should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--knowledge", doc_path, "--selftest"])
        if rc != EXIT_USAGE:
            fails.append("V7 --selftest with run flags should rc=2"
                         " (rc=%d)" % rc)

        # V8 calendar dates: month 13 and a 7-digit shape are reds.
        doc8 = write_doc("date_reds.json", [entry(
            id="CI-K-DATE-FORMS",
            anchors=[{"kind": "date", "value": "20261301"},
                     {"kind": "date", "value": "2026121"}])])
        rc, out, _ = _selftest_vector(["--knowledge", doc8])
        date_reds = [row for row in red_checks(out)
                     if row.get("check") == "anchor"]
        if rc != 0 or len(date_reds) != 2 \
                or "calendar" not in " | ".join(
                    row.get("detail", "") for row in date_reds):
            fails.append("V8 should carry 2 calendar-date reds"
                         " (rc=%d out=%r)" % (rc, out))

        # V9 gate tokens and advisory warns: gate9 is red on the frozen
        # fallback, an unknown item field is warn, a lone warn keeps ok.
        doc9 = write_doc("gate_warn.json", [
            entry(id="CI-K-GATE-TOKENS", gates=["gate9"], rank=1),
        ])
        rc, out, _ = _selftest_vector(["--knowledge", doc9])
        gate_reds = [row for row in red_checks(out)
                     if row.get("check") == "gate"]
        if rc != 0 or len(gate_reds) != 1 or "gate9" not in out \
                or "warn=1" not in out or "ok=false" not in out:
            fails.append("V9 should carry 1 gate red plus 1 warn"
                         " (rc=%d out=%r)" % (rc, out))
        doc9b = write_doc("warn_only.json", [entry(), entry(
            id="CI-K-WARN-ONLY", extra="note")])
        rc, out, _ = _selftest_vector(["--knowledge", doc9b])
        if rc != 0 or "warn=1" not in out or "red=0" not in out \
                or "ok=true" not in out:
            fails.append("V9 a lone warn should keep ok=true rc=0"
                         " (rc=%d out=%r)" % (rc, out))

        # V10 landed canon shape: sectioned items judged under the canon's
        # own vocab.phases / vocab.gates; per-face reds stay named; the
        # counts claim and the empty canon are judged too.
        clean_sectioned = write_json("sectioned.json",
                                     json.loads(json.dumps(SECTIONED_DOC)))
        rc, out, _ = _selftest_vector(["--knowledge", clean_sectioned])
        if rc != 0 or red_checks(out) or "items=2" not in out \
                or "red=0" not in out:
            fails.append("V10 sectioned canon should pass rc=0 zero red"
                         " (rc=%d out=%r)" % (rc, out))
        bad_sectioned = json.loads(json.dumps(SECTIONED_DOC))
        bad_sectioned["pathology"][0]["anchors"]["furnace_runs"] = \
            ["4901478394"]
        bad_sectioned["precedents"][0]["phase"] = "PH9"
        bad_sectioned["precedents"][0]["gate"] = "gate9"
        bad_sectioned["counts"]["total_items"] = 3
        doc10b = write_json("sectioned_reds.json", bad_sectioned)
        rc, out, _ = _selftest_vector(["--knowledge", doc10b])
        reds10 = red_checks(out)
        needle10 = ("11-digit", "outside the vocabulary", "gate9",
                    "counts.total_items=3")
        if rc != 0 or len(reds10) != 4 \
                or not all(any(n in row.get("detail", "")
                               for row in reds10) for n in needle10):
            fails.append("V10 tampered sections should carry 4 named reds"
                         " (rc=%d reds=%s)" % (rc, canon(reds10)))
        no_material = json.loads(json.dumps(SECTIONED_DOC))
        no_material["pathology"][0]["anchors"] = {}
        doc10c = write_json("sectioned_no_anchors.json", no_material)
        rc, out, _ = _selftest_vector(["--knowledge", doc10c])
        if rc != 0 or len([row for row in red_checks(out)
                           if row.get("check") == "anchor"]) != 1 \
                or "no first-hand anchor material" not in out:
            fails.append("V10 empty anchor surface should be one red"
                         " (rc=%d out=%r)" % (rc, out))
        empty_canon = write_json("empty_canon.json",
                                 {"schema": KNOWLEDGE_SCHEMA})
        rc, out, _ = _selftest_vector(["--knowledge", empty_canon])
        if rc != 0 or "items=0" not in out or "red=0" not in out:
            fails.append("V10 empty canon should judge clean rc=0"
                         " (rc=%d out=%r)" % (rc, out))
        ghost_ref = json.loads(json.dumps(SECTIONED_DOC))
        ghost_ref["precedents"][0]["refs"] = ["see CI-K-GHOST in prose"]
        doc10d = write_json("sectioned_ghost.json", ghost_ref)
        rc, out, _ = _selftest_vector(["--knowledge", doc10d])
        if rc != 0 or len([row for row in red_checks(out)
                           if row.get("check") == "ref"]) != 1:
            fails.append("V10 prose ghost mention should be one ref red"
                         " (rc=%d out=%r)" % (rc, out))

        # V11 object anchor surface: value forms hold on furnace_runs /
        # commits / dates; the ISO dash shape is named with its furnace.
        obj_doc = write_json("object_anchors.json", {
            "schema": KNOWLEDGE_SCHEMA,
            "pathology": [{
                "id": "CI-K-OBJ-1", "name": "n", "phase": "PH0",
                "gate": "gate1",
                "anchors": {"furnace_runs": ["4901478394"],
                            "commits": ["0914145Z"],
                            "dates": ["2026-12-13"],
                            "baseline": "0914145/run 49064485420"},
            }],
        })
        rc, out, _ = _selftest_vector(["--knowledge", obj_doc])
        obj_reds = [row for row in red_checks(out)
                    if row.get("check") == "anchor"]
        obj_join = " | ".join(row.get("detail", "") for row in obj_reds)
        if rc != 0 or len(obj_reds) != 3 \
                or not all(n in obj_join for n in
                           ("11-digit", "lowercase hex", "ISO dash",
                            "49063764278")):
            fails.append("V11 object surface should carry 3 form reds"
                         " (rc=%d reds=%s)" % (rc, obj_join))
        prose_doc = write_json("object_prose.json", {
            "schema": KNOWLEDGE_SCHEMA,
            "pathology": [{
                "id": "CI-K-OBJ-2", "name": "n", "phase": "PH0",
                "gate": "gate1",
                "anchors": {"furnace_runs": [], "commits": [],
                            "baseline": "0914145/run 49064485420",
                            "card": "D:/CI/cards/x.md", "line": 16},
            }],
        })
        rc, out, _ = _selftest_vector(["--knowledge", prose_doc])
        if rc != 0 or red_checks(out):
            fails.append("V11 empty arrays with baseline/card prose should"
                         " pass rc=0 (rc=%d out=%r)" % (rc, out))

        # V12 ledger row namespace: row ids / supersedes / id_pattern are
        # masked (not references); a prose ghost mention stays a red.
        mask_ledger = os.path.join(work, "mask-ledger.jsonl")
        _write_text(mask_ledger, "\n".join([
            canon({"id": "CI-K-FURNACE-01", "run": 49014783946,
                   "commit": "9d3535c", "date": "20261213",
                   "supersedes": "CI-K-FURNACE-00",
                   "id_pattern": "CI-K-FURNACE-NN"}),
            canon({"id": "CI-K-FURNACE-02", "run": "48748313199",
                   "commit": "bfdcefd",
                   "superseded_by": "CI-K-FURNACE-01"}),
            canon({"id": "CI-K-FURNACE-03",
                   "note": "see CI-K-GHOST in a note field"}),
        ]) + "\n")
        rc, out, _ = _selftest_vector(
            ["--knowledge", clean_sectioned, "--anchor-ledger",
             mask_ledger])
        ledger_reds12 = [row for row in red_checks(out)
                         if row.get("check") == "ledger"]
        if rc != 0 or len(ledger_reds12) != 1 \
                or not any("CI-K-GHOST" in row.get("detail", "")
                           for row in ledger_reds12):
            fails.append("V12 masked namespace should leave only the prose"
                         " ghost red (rc=%d reds=%s)"
                         % (rc, canon(ledger_reds12)))
        for needle in ("CI-K-FURNACE-00", "CI-K-FURNACE-NN"):
            if any(needle in row.get("detail", "") for row in ledger_reds12):
                fails.append("V12 masked field %s must not be a dangling"
                             " red" % needle)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fails:
        for line in fails:
            sys.stderr.write("SELFTEST FAIL %s\n" % line)
        return EXIT_SELFTEST
    sys.stdout.write("%s (12 vectors)\n" % SELFTEST_MARK)
    return EXIT_OK


def build_parser():
    parser = argparse.ArgumentParser(
        prog="ci_knowledge_validate.py",
        description="Knowledge-intake gate: validate a ci-knowledge.json"
                    " update against the schema, the anchor forms, the S07"
                    " crosswalk references, the phase vocabulary, and the"
                    " anchor ledger (schema"
                    " rocqwash-ci-knowledge-validate/1; findings are data,"
                    " pass/fail travels in the report's ok field).")
    parser.add_argument("--knowledge", default="",
                        help="ci-knowledge.json to judge (required unless"
                             " --selftest)")
    parser.add_argument("--crosswalk", default="",
                        help="S07 gate-crosswalk json (schema"
                             " rocqwash-ci-gate-crosswalk/1); its CI-K-*"
                             " references must resolve")
    parser.add_argument("--phases", default="",
                        help="phase-axis json overriding the canon's"
                             " vocab.phases and the frozen PH0-PH7"
                             " fallback")
    parser.add_argument("--anchor-ledger", default="",
                        help="anchor ledger jsonl reconciling first-hand"
                             " anchors both ways")
    parser.add_argument("--out", default="",
                        help="write the one-line report json here (rc 0"
                             " path only)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the temporary-fixture vector group")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.selftest:
        if args.knowledge or args.crosswalk or args.phases \
                or args.anchor_ledger or args.out:
            parser.error("--selftest takes no run flags")
        return selftest()
    if not args.knowledge:
        parser.error("--knowledge P is required unless --selftest")
    try:
        return run(args, Streams())
    except InputError as exc:
        sys.stderr.write("%s: %s\n" % (TOOL, exc))
        return EXIT_INPUT


if __name__ == "__main__":
    sys.exit(main())
