#!/usr/bin/env python3
# -*- coding: ascii -*-
"""rwf-wave/1 declarative wave spec validator (engine face: rwf_spec).

This face is the mechanical gate for declarative wave specs of kind
``rwf-wave/1``.  It validates one JSON document and exits; it never executes
gate commands (subprocess belongs to the gate execution site of the runner,
not to this face).  Pure stdlib, no network.

Spec contract (rwf-wave/1)
--------------------------
A wave spec is one JSON object with EXACTLY the following top-level keys.
Missing required keys and unknown keys are both red (strict shape; the key
set is the contract).  Dotted field paths name the offending key in every red.

    {
      "wave": {
        "id":      non-empty string, grammar ^[a-z0-9][a-z0-9._-]*$
                   (journal rows and carrier names derive from it),
        "version": non-empty string,
        "budget":  finite number > 0 (unit is the wave's own choice; only
                   positivity and finiteness are enforced),
        "carrier": non-empty string (carrier face name or carrier path)
      },
      "shared":  non-empty path string, or null,
      "phases":  [ phase... ]  (at least one; a wave is its phase graph),
      "plugins": { five fixed slots, see below },
      "prm":     { "enabled": bool,
                   "rubric_ver": non-empty string matching
                                ^R-PRM-[0-9]+\\.[0-9]+$   (shape only; which
                                rubric generation is current is a calibration
                                decision, not a shape decision),
                   "domain": non-empty string },
      "holes":   [ hole... ]
    }

    phase = {
      "name":  non-empty string.  Duplicate phase names are NOT red: the
               official engine collapses same-name markers into one node
               (dynamic-workflows SKILL.md, section 8).
      "seats": [ seat... ],   possibly empty
      "gates": [ gate... ],   possibly empty
      "join":  "all" | "seq"  (enum).
               "all" = barrier: the next phase starts once every seat result
               of this phase has landed.
               "seq" = ordered hand-off: pipeline form.
    }

    seat = {
      "name":              non-empty string; unique across the WHOLE wave,
      "ask_template":      non-empty string; must contain NO volatile values
                           (timestamp / run-id / literal round counter; see
                           the screen below),
      "result_schema_ref": optional non-empty string (result contract face;
                           resolved by the engine at load),
      "owner_file":        optional non-empty string; the basename must be
                           ASCII (engine discipline: ASCII filenames)
    }

    gate = {
      "name":           non-empty string,
      "cmd":            argv ARRAY: non-empty list of non-empty strings.
                        Never a shell string.  The gate command stays a
                        literal and everything variable goes into the args
                        array (dynamic-workflows SKILL.md, section 5).
      "expect_rc":      int in 0..255.  A nonzero exit code is a value, not a
                        failure of the harness: the gate declares the one
                        exit code it accepts (SKILL.md section 5).
      "capture_stderr": bool, required.
    }

    plugins = {
      "before_intake":       [entry...],
      "after_route":         [entry...],
      "ask_transform":       [entry...],
      "receipt_adjudicator": [entry...],
      "feedback_sink":       [entry...]
    }
    All five slots are required; each is a possibly empty array.  Every slot
    resolves registered-plugin-first with built-in fallback at engine load;
    this face only checks entry FORM.  An entry is either
      (a) a face name: ^[a-z][a-z0-9_-]*$ (bound through the engine plugin
          registry at load), or
      (b) an existing script path: a string containing "/" or "\\" or ending
          in ".py"; absolute paths are checked as-is, relative paths resolve
          against the spec file's directory.  A path-like entry that does not
          exist on disk is red.

    hole = { "name": non-empty string, "type": non-empty string matching
             ^[a-z][a-z0-9_.-]*$ }
    Holes are the user-fill slots of the spec (seed bodies that a resume
    replays and an amend revises).  Unknown keys inside a hole entry are red.

Validation rules this face enforces (ask contract, rule -> codes)
----------------------------------------------------------------
    R1  unique seat names per wave ............. PH-E-SEAT-DUP
    R2  no volatile values in ask_template ....  PH-C9-VOLATILE
    R3  gate cmd is an argv array, never a
        shell string ..........................  PH-C7-GATE-CMD-NOTARGV
                                                  (+ PH-E-GATE-CMD,
                                                     PH-E-GATE-CMD-ELEM)
    R4  join enum .............................  PH-E-JOIN-ENUM
    R5  plugin entries are face names or
        existing script paths .................  PH-C7-PLUGIN-ENTRY
                                                  (+ PH-E-PLUGIN-ENTRYTYPE)
    R6  holes entries carry {name, type} ......  PH-E-HOLE-SHAPE
                                                  (+ PH-C7-HOLE-*)

Volatile-value screen (rule R2, lexical and conservative: it catches the
common literal forms, not every paraphrase).  Rationale: a replayable run
cannot contain volatile values (the official engine rejects Date.now-style
values at compile time; SKILL.md replay table), and a baked literal in a
template diverges from the value replayed from the journal on resume --
which is the C9 divergence family.  Misplacing volatile content into a
replayable template is the C7 misplaced-shape family.
    timestamp: \\b20\\d{6}\\b  or  \\b20\\d{2}-\\d{2}-\\d{2}\\b
    run-id:    \\bdwfrun-[0-9a-f]{6,}\\b  or  \\brun[# ]?\\d{4,}\\b (ci)
    counter:   \\b(round|attempt|iter|rev)[ -]?\\d+\\b (ci), or the CJK
               round form (matched via \\u escapes so this file stays ASCII)

Pathology registry (family prefixes)
------------------------------------
    PH-C7-*  misplaced or unknown shape: a key present with the wrong shape,
             a missing required key, an unknown key, a shell-string cmd, a
             path-like plugin entry that does not exist.  The validator must
             name the field (precedent: strict spec-shape rejection in the
             PRM pack face, iteration cluster C7).
    PH-C9-*  volatile or derived content that diverges on replay: baked
             timestamp/run-id/counter in a template; a fresh verdict that
             diverges from the settled journal verdict (precedent: derived
             summaries diverging from the original bytes, cluster C9).
    PH-E-*   enum / value faults (join value, bad number, bad grammar).
    PH-D-*   engine discipline faults (non-ASCII filename).

Red line format (two-form signature)
------------------------------------
    RED <code> field=<dotted-path> :: <human form>
The machine form is the token sequence up to " :: " (parseable, one line);
the human form names the offending excerpt.  Every red found is printed;
none is suppressed (full listing, no half report).

Journal contract (append-only)
------------------------------
With --journal PATH --step-id ID, one JSONL row is appended per validation:

    {"step_id": ..., "spec_sha256": <hex of the raw spec bytes>,
     "result_ref": "<spec basename>#GREEN" or "<spec basename>#REDS=<n>",
     "verdict": "pass" | "red"}

  - rows are only ever appended; this face never rewrites or truncates a
    journal it did not write;
  - replay: if a settled row already carries the same spec_sha256, the fresh
    verdict must equal the settled verdict.  A mismatch is red
    PH-C9-REPLAY-DIVERGE and nothing is appended (resume = replay of settled
    entries; a derived verdict that diverges from the settled one is a C9
    divergence);
  - idempotency: a byte-identical row is not appended twice (zero re-rows;
    seen-set precedent of the PRM ledger);
  - rows are appended LF-terminated (append writes pass newline="\n"; no
    CRLF byte-face drift on Windows).

Exit codes
----------
    0  spec green
    1  spec red (all red lines printed)
    2  tool-side fault: bad usage (argparse exits 2 by itself), unreadable
       spec, unreadable or contract-violating journal.  Faults print
       "FAULT ..." on stderr and never masquerade as spec reds.

Malformed spec bytes (not valid UTF-8 JSON) are a spec red
(PH-C7-JSONPARSE, field <root>), not a fault: the artifact is the thing
that failed.
"""

import argparse
import copy
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile

FACE = "rwf_spec"
SPEC_KIND = "rwf-wave/1"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

TOP_KEYS = ("wave", "shared", "phases", "plugins", "prm", "holes")
WAVE_KEYS = ("id", "version", "budget", "carrier")
PHASE_KEYS = ("name", "seats", "gates", "join")
SEAT_KEYS = ("name", "ask_template")
SEAT_OPT_KEYS = ("result_schema_ref", "owner_file")
GATE_KEYS = ("name", "cmd", "expect_rc", "capture_stderr")
PRM_KEYS = ("enabled", "rubric_ver", "domain")
HOLE_KEYS = ("name", "type")
PLUGIN_SLOTS = ("before_intake", "after_route", "ask_transform",
                "receipt_adjudicator", "feedback_sink")
JOIN_VALUES = ("all", "seq")

FACE_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
WAVE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
HOLE_TYPE_RE = re.compile(r"^[a-z][a-z0-9_.-]*$")
RUBRIC_RE = re.compile(r"^R-PRM-[0-9]+\.[0-9]+$")

TS_RE = re.compile(r"\b20\d{6}\b|\b20\d{2}-\d{2}-\d{2}\b")
RUNID_RE = re.compile(r"\bdwfrun-[0-9a-f]{6,}\b|\brun[# ]?\d{4,}\b", re.IGNORECASE)
COUNTER_RE = re.compile(
    r"\b(?:round|attempt|iter|rev)[ -]?\d+\b|\u7b2c\d+\u8f6e", re.IGNORECASE)
VOLATILE_FAMILIES = (("timestamp", TS_RE), ("run-id", RUNID_RE),
                     ("counter", COUNTER_RE))

JOURNAL_KEYS = ("step_id", "spec_sha256", "result_ref", "verdict")
VERDICTS = ("pass", "red")


class Red(object):
    """One failed check: machine form (code + field) plus human form."""

    __slots__ = ("code", "field", "human")

    def __init__(self, code, field, human):
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "RED %s field=%s :: %s" % (self.code, self.field, self.human)


def _add(reds, code, field, human):
    reds.append(Red(code, field, human))


def _clip(text, limit=48):
    text = " ".join(str(text).split())
    text = text.replace("::", ":")
    if len(text) > limit:
        text = text[:limit] + "..."
    return text


def _needs(reds, cond, code, field, human):
    """Add one red when cond is false; return cond."""
    if not cond:
        _add(reds, code, field, human)
    return cond


def _is_str(value):
    return isinstance(value, str)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _nonempty_str(value):
    return _is_str(value) and value != ""


def _strict_keys(reds, obj, required, optional, prefix, field):
    """C7 strict shape: missing required keys and unknown keys are both red."""
    for key in required:
        if key not in obj:
            _add(reds, prefix + "-MISSINGKEY", "%s.%s" % (field, key),
                 "required key is missing")
    for key in obj:
        if key not in required and key not in optional:
            _add(reds, prefix + "-UNKNOWNKEY", "%s.%s" % (field, key),
                 "unknown key under %s (strict shape: the contract fixes the key set)" % field)


def _volatile_hits(text):
    hits = []
    for label, rx in VOLATILE_FAMILIES:
        for match in rx.finditer(text):
            hits.append('%s "%s"' % (label, _clip(match.group(0), 32)))
    return hits


def _validate_wave(wave, reds):
    if not _needs(reds, isinstance(wave, dict), "PH-C7-WAVE-NOTOBJ", "wave",
                  "wave must be a JSON object"):
        return
    _strict_keys(reds, wave, WAVE_KEYS, (), "PH-C7-WAVE", "wave")
    wave_id = wave.get("id")
    if _needs(reds, _nonempty_str(wave_id), "PH-E-WAVE-ID", "wave.id",
              "wave.id must be a non-empty string"):
        if not WAVE_ID_RE.match(wave_id):
            _add(reds, "PH-E-WAVE-ID", "wave.id",
                 "wave.id %r violates the grammar ^[a-z0-9][a-z0-9._-]*$" % _clip(wave_id))
    _needs(reds, _nonempty_str(wave.get("version")), "PH-E-WAVE-VERSION",
           "wave.version", "wave.version must be a non-empty string")
    budget = wave.get("budget")
    if _needs(reds, _is_num(budget), "PH-E-WAVE-BUDGET", "wave.budget",
              "wave.budget must be a number"):
        if not (math.isfinite(budget) and budget > 0):
            _add(reds, "PH-E-WAVE-BUDGET", "wave.budget",
                 "wave.budget must be finite and > 0, got %r" % (budget,))
    _needs(reds, _nonempty_str(wave.get("carrier")), "PH-E-WAVE-CARRIER",
           "wave.carrier",
           "wave.carrier must be a non-empty string (carrier face name or path)")


def _validate_seat(seat, field, reds):
    if not _needs(reds, isinstance(seat, dict), "PH-C7-SEAT-NOTOBJ", field,
                  "seat must be a JSON object"):
        return
    _strict_keys(reds, seat, SEAT_KEYS, SEAT_OPT_KEYS, "PH-C7-SEAT", field)
    _needs(reds, _nonempty_str(seat.get("name")), "PH-E-SEAT-NAME",
           field + ".name", "seat name must be a non-empty string")
    template = seat.get("ask_template")
    if _needs(reds, _nonempty_str(template), "PH-E-SEAT-TEMPLATE",
              field + ".ask_template",
              "ask_template must be a non-empty string"):
        hits = _volatile_hits(template)
        if hits:
            _add(reds, "PH-C9-VOLATILE", field + ".ask_template",
                 "volatile value(s) baked into a replayable template (%s); "
                 "reference replayed upstream results instead" % "; ".join(hits))
    ref = seat.get("result_schema_ref")
    if ref is not None:
        _needs(reds, _nonempty_str(ref), "PH-E-SEAT-SCHEMAREF",
               field + ".result_schema_ref",
               "result_schema_ref must be a non-empty string when present")
    owner = seat.get("owner_file")
    if owner is not None:
        if _needs(reds, _nonempty_str(owner), "PH-D-OWNERFILE-ASCII",
                  field + ".owner_file",
                  "owner_file must be a non-empty string when present"):
            base = owner.replace("\\", "/").split("/")[-1]
            if not all(ord(ch) < 128 for ch in base):
                _add(reds, "PH-D-OWNERFILE-ASCII", field + ".owner_file",
                     "owner_file basename %r is not ASCII "
                     "(engine discipline: ASCII filenames)" % _clip(base))


def _validate_gate(gate, field, reds):
    if not _needs(reds, isinstance(gate, dict), "PH-C7-GATE-NOTOBJ", field,
                  "gate must be a JSON object"):
        return
    _strict_keys(reds, gate, GATE_KEYS, (), "PH-C7-GATE", field)
    _needs(reds, _nonempty_str(gate.get("name")), "PH-E-GATE-NAME",
           field + ".name", "gate name must be a non-empty string")
    if "cmd" in gate:
        cmd = gate.get("cmd")
        if isinstance(cmd, str):
            _add(reds, "PH-C7-GATE-CMD-NOTARGV", field + ".cmd",
                 "gate cmd is a shell string (%s); the contract takes an "
                 "argv array -- the command stays a literal, everything "
                 "variable goes into the args array" % _clip(cmd))
        elif not _needs(reds, isinstance(cmd, list) and len(cmd) > 0,
                        "PH-E-GATE-CMD", field + ".cmd",
                        "gate cmd must be a non-empty argv array"):
            pass
        else:
            for i, arg in enumerate(cmd):
                if not _nonempty_str(arg):
                    _add(reds, "PH-E-GATE-CMD-ELEM", "%s.cmd[%d]" % (field, i),
                         "argv element must be a non-empty string, got %r" % _clip(arg))
    if "expect_rc" in gate:
        expect = gate.get("expect_rc")
        if not (_is_int(expect) and 0 <= expect <= 255):
            _add(reds, "PH-E-GATE-EXPECTRC", field + ".expect_rc",
                 "expect_rc must be an int in 0..255 (a nonzero exit code is "
                 "a value the gate declares), got %r" % (expect,))
    if "capture_stderr" in gate:
        if not isinstance(gate.get("capture_stderr"), bool):
            _add(reds, "PH-E-GATE-CAPTURE", field + ".capture_stderr",
                 "capture_stderr must be a bool")


def _validate_phase(phase, index, reds):
    field = "phases[%d]" % index
    if not _needs(reds, isinstance(phase, dict), "PH-C7-PHASE-NOTOBJ", field,
                  "phase must be a JSON object"):
        return
    _strict_keys(reds, phase, PHASE_KEYS, (), "PH-C7-PHASE", field)
    _needs(reds, _nonempty_str(phase.get("name")), "PH-E-PHASE-NAME",
           field + ".name", "phase name must be a non-empty string")
    seats = phase.get("seats")
    if _needs(reds, isinstance(seats, list), "PH-C7-SEATS-NOTLIST",
              field + ".seats", "seats must be an array (possibly empty)"):
        for j, seat in enumerate(seats):
            _validate_seat(seat, "%s.seats[%d]" % (field, j), reds)
    gates = phase.get("gates")
    if _needs(reds, isinstance(gates, list), "PH-C7-GATES-NOTLIST",
              field + ".gates", "gates must be an array (possibly empty)"):
        for j, gate in enumerate(gates):
            _validate_gate(gate, "%s.gates[%d]" % (field, j), reds)
    join = phase.get("join")
    _needs(reds, _is_str(join) and join in JOIN_VALUES, "PH-E-JOIN-ENUM",
           field + ".join",
           "join must be one of %s ('all' = barrier for every seat result; "
           "'seq' = ordered pipeline hand-off), got %r" % (str(JOIN_VALUES), join))


def _looks_like_path(entry):
    return ("/" in entry) or ("\\" in entry) or entry.endswith(".py")


def _validate_plugins(plugins, base_dir, reds):
    if not _needs(reds, isinstance(plugins, dict), "PH-C7-PLUGINS-NOTOBJ",
                  "plugins", "plugins must be a JSON object"):
        return
    _strict_keys(reds, plugins, PLUGIN_SLOTS, (), "PH-C7-PLUGINS", "plugins")
    for slot in PLUGIN_SLOTS:
        entries = plugins.get(slot)
        if not isinstance(entries, list):
            continue  # missing or non-list slot already red by _strict_keys / below
        if not isinstance(plugins.get(slot), list):
            continue
        for i, entry in enumerate(entries):
            efield = "plugins.%s[%d]" % (slot, i)
            if not _needs(reds, _is_str(entry), "PH-E-PLUGIN-ENTRYTYPE", efield,
                          "plugin entry must be a string"):
                continue
            if entry == "":
                _add(reds, "PH-C7-PLUGIN-ENTRY", efield,
                     "plugin entry is empty; give a face name or an existing script path")
            elif _looks_like_path(entry):
                if os.path.isabs(entry):
                    path = entry
                else:
                    path = os.path.join(base_dir, entry)
                if not os.path.isfile(path):
                    _add(reds, "PH-C7-PLUGIN-ENTRY", efield,
                         "plugin entry is a path-like script that does not "
                         "exist: %s (resolved %s)" % (entry, path))
            elif not FACE_NAME_RE.match(entry):
                _add(reds, "PH-C7-PLUGIN-ENTRY", efield,
                     "plugin entry %r is neither a face name (^%s) nor an "
                     "existing script path" % (_clip(entry), FACE_NAME_RE.pattern))


def _validate_prm(prm, reds):
    if not _needs(reds, isinstance(prm, dict), "PH-C7-PRM-NOTOBJ", "prm",
                  "prm must be a JSON object"):
        return
    _strict_keys(reds, prm, PRM_KEYS, (), "PH-C7-PRM", "prm")
    if not isinstance(prm.get("enabled"), bool):
        _add(reds, "PH-E-PRM-ENABLED", "prm.enabled", "prm.enabled must be a bool")
    rubric = prm.get("rubric_ver")
    if _needs(reds, _nonempty_str(rubric), "PH-E-PRM-RUBRIC", "prm.rubric_ver",
              "prm.rubric_ver must be a non-empty string"):
        if not RUBRIC_RE.match(rubric):
            _add(reds, "PH-E-PRM-RUBRIC", "prm.rubric_ver",
                 "prm.rubric_ver %r violates the grammar ^R-PRM-<n>.<m>$" % _clip(rubric))
    _needs(reds, _nonempty_str(prm.get("domain")), "PH-E-PRM-DOMAIN",
           "prm.domain", "prm.domain must be a non-empty string")


def _validate_holes(holes, reds):
    if not _needs(reds, isinstance(holes, list), "PH-C7-HOLES-NOTLIST",
                  "holes", "holes must be an array"):
        return
    for i, hole in enumerate(holes):
        field = "holes[%d]" % i
        if not _needs(reds, isinstance(hole, dict), "PH-C7-HOLE-NOTOBJ", field,
                      "hole entry must be a JSON object carrying name and type"):
            continue
        _strict_keys(reds, hole, HOLE_KEYS, (), "PH-C7-HOLE", field)
        if not _nonempty_str(hole.get("name")):
            _add(reds, "PH-E-HOLE-SHAPE", field + ".name",
                 "hole entry must carry a non-empty string name")
        if not _nonempty_str(hole.get("type")):
            _add(reds, "PH-E-HOLE-SHAPE", field + ".type",
                 "hole entry must carry a non-empty string type")
        elif not HOLE_TYPE_RE.match(hole["type"]):
            _add(reds, "PH-E-HOLE-SHAPE", field + ".type",
                 "hole type %r violates the grammar ^[a-z][a-z0-9_.-]*$" % _clip(hole["type"]))


def validate_spec(root, base_dir=None):
    """Validate one decoded spec object; return the red list (empty = green)."""
    reds = []
    if not _needs(reds, isinstance(root, dict), "PH-C7-ROOT-NOTOBJ", "<root>",
                  "spec root must be a JSON object"):
        return reds
    _strict_keys(reds, root, TOP_KEYS, (), "PH-C7-ROOT", "<root>")
    if "wave" in root:
        _validate_wave(root["wave"], reds)
    shared = root.get("shared")
    if "shared" in root and shared is not None:
        _needs(reds, _nonempty_str(shared), "PH-E-SHARED-TYPE", "shared",
               "shared must be a non-empty path string or null, got %r" % _clip(shared))
    if "phases" in root:
        phases = root["phases"]
        if _needs(reds, isinstance(phases, list), "PH-C7-PHASES-NOTLIST",
                  "phases", "phases must be an array"):
            if _needs(reds, len(phases) > 0, "PH-C7-PHASES-EMPTY", "phases",
                      "phases must carry at least one phase (a wave is its phase graph)"):
                seen_seats = {}
                for i, phase in enumerate(phases):
                    _validate_phase(phase, i, reds)
                    seats = phase.get("seats") if isinstance(phase, dict) else None
                    if isinstance(seats, list):
                        for j, seat in enumerate(seats):
                            if isinstance(seat, dict) and _nonempty_str(seat.get("name")):
                                name = seat["name"]
                                if name in seen_seats:
                                    _add(reds, "PH-E-SEAT-DUP",
                                         "phases[%d].seats[%d].name" % (i, j),
                                         "seat name %r is not unique across the "
                                         "wave; first bound at %s"
                                         % (name, seen_seats[name]))
                                else:
                                    seen_seats[name] = "phases[%d].seats[%d].name" % (i, j)
    if "plugins" in root:
        _validate_plugins(root["plugins"], base_dir if base_dir else os.getcwd(), reds)
    if "prm" in root:
        _validate_prm(root["prm"], reds)
    if "holes" in root:
        _validate_holes(root["holes"], reds)
    return reds


def _fault(message):
    sys.stderr.write("FAULT %s\n" % message)
    sys.exit(RC_FAULT)


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def _journal_rows(path):
    """Read a journal file; [] when absent. Contract violations are faults."""
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, raw_line in enumerate(handle, 1):
            text = raw_line.strip()
            if not text:
                continue
            try:
                row = json.loads(text)
            except ValueError:
                _fault("journal row %d is not JSON: %s" % (lineno, path))
            if not isinstance(row, dict) or set(row.keys()) != set(JOURNAL_KEYS):
                _fault("journal row %d violates the row contract (exactly %s, "
                       "all non-empty strings): %s"
                       % (lineno, ", ".join(JOURNAL_KEYS), path))
            for key in JOURNAL_KEYS:
                if not _nonempty_str(row.get(key)):
                    _fault("journal row %d field %s must be a non-empty string: %s"
                           % (lineno, key, path))
            if row["verdict"] not in VERDICTS:
                _fault("journal row %d verdict must be one of %s: %s"
                       % (lineno, str(VERDICTS), path))
            rows.append(row)
    return rows


def validate_file(spec_path, journal_path=None, step_id=None):
    """Validate one spec file; returns (rc, reds).

    Appends a journal row when journal_path is given.  Journal row shape and
    replay rules are documented in the module docstring.
    """
    try:
        with open(spec_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("spec unreadable: %s" % exc)
    digest = _sha256_hex(raw)
    try:
        root = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        return RC_RED, [Red("PH-C7-JSONPARSE", "<root>",
                            "spec bytes are not valid UTF-8 JSON: %s" % exc)]
    base_dir = os.path.dirname(os.path.abspath(spec_path))
    reds = validate_spec(root, base_dir=base_dir)
    verdict = "red" if reds else "pass"
    if journal_path is not None:
        if not step_id:
            _fault("--journal requires --step-id (journal rows carry step_id "
                   "by contract)")
        rows = _journal_rows(journal_path)
        for row in rows:
            if row["spec_sha256"] == digest and row["verdict"] != verdict:
                reds.append(Red("PH-C9-REPLAY-DIVERGE", "journal",
                                "settled journal row for sha256 %s carries "
                                "verdict %r; fresh verdict %r diverges (resume "
                                "replays settled entries; nothing appended)"
                                % (digest[:12], row["verdict"], verdict)))
                return RC_RED, reds
        new_row = {
            "step_id": step_id,
            "spec_sha256": digest,
            "result_ref": "%s#%s" % (os.path.basename(spec_path),
                                     "GREEN" if verdict == "pass"
                                     else "REDS=%d" % len(reds)),
            "verdict": verdict,
        }
        if not any(row == new_row for row in rows):
            # newline="\n": journal rows are LF-terminated on every platform
            # (no CRLF byte-face drift on Windows)
            with open(journal_path, "a", encoding="utf-8",
                      newline="\n") as handle:
                handle.write(json.dumps(new_row, ensure_ascii=True) + "\n")
    return (RC_RED if reds else RC_GREEN), reds


def _mini_wave():
    """The valid mini-wave used by the selftest vectors."""
    return {
        "wave": {"id": "mini-wave", "version": "1.0.0", "budget": 60,
                 "carrier": "builtin.std"},
        "shared": None,
        "phases": [
            {
                "name": "Intake and route",
                "seats": [
                    {
                        "name": "intake",
                        "ask_template": "Read the shared cache document named "
                                        "by {{shared.path}} and produce the "
                                        "intake summary.",
                        "result_schema_ref": "faces-intake-result",
                        "owner_file": "work/intake.md",
                    }
                ],
                "gates": [
                    {
                        "name": "json-wellformed",
                        "cmd": ["python", "-I", "tools/json_check.py",
                                "out/intake.json"],
                        "expect_rc": 0,
                        "capture_stderr": True,
                    }
                ],
                "join": "all",
            },
            {
                "name": "Adjudicate receipt",
                "seats": [
                    {
                        "name": "adjudicator",
                        "ask_template": "Adjudicate the intake receipt against "
                                        "the result schema and report the verdict.",
                    }
                ],
                "gates": [],
                "join": "seq",
            },
        ],
        "plugins": {
            "before_intake": [],
            "after_route": ["route-logger"],
            "ask_transform": [],
            "receipt_adjudicator": ["receipt-face"],
            "feedback_sink": [],
        },
        "prm": {"enabled": True, "rubric_ver": "R-PRM-1.3", "domain": "mini-wave"},
        "holes": [{"name": "carrier-note", "type": "ask-body"}],
    }


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _expect_red(tag, desc, obj, want_code, want_field, base_dir=None):
    reds = validate_spec(obj, base_dir=base_dir)
    hit = any(r.code == want_code and r.field == want_field for r in reds)
    return _report(tag, desc, hit, "RED %s field=%s" % (want_code, want_field),
                   [r.line() for r in reds])


def _expect_green(tag, desc, obj, base_dir=None):
    reds = validate_spec(obj, base_dir=base_dir)
    return _report(tag, desc, not reds, "zero reds", [r.line() for r in reds])


def _journal_vector_consistent():
    """v13: replay of a settled green row is green; byte-identical rerun adds no row."""
    tmp = tempfile.mkdtemp(prefix="rwf_spec_selftest_")
    try:
        spec_path = os.path.join(tmp, "spec.json")
        data = json.dumps(_mini_wave(), ensure_ascii=True,
                          sort_keys=True).encode("utf-8")
        with open(spec_path, "wb") as handle:
            handle.write(data)
        digest = _sha256_hex(data)
        journal_path = os.path.join(tmp, "journal.jsonl")
        settled = {"step_id": "s1", "spec_sha256": digest,
                   "result_ref": "spec.json#GREEN", "verdict": "pass"}
        with open(journal_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(settled, ensure_ascii=True) + "\n")
        rc1, reds1 = validate_file(spec_path, journal_path=journal_path,
                                   step_id="s1")
        rows1 = _journal_rows(journal_path)
        rc2, _reds2 = validate_file(spec_path, journal_path=journal_path,
                                    step_id="s1")
        rows2 = _journal_rows(journal_path)
        with open(journal_path, "rb") as handle:
            journal_bytes = handle.read()
        lf_clean = b"\r" not in journal_bytes
        ok = (rc1 == RC_GREEN and not reds1 and rc2 == RC_GREEN
              and len(rows1) == 1 and len(rows2) == 1
              and lf_clean)
        detail = ("rc1=%d rows1=%d rc2=%d rows2=%d lf_clean=%s"
                  % (rc1, len(rows1), rc2, len(rows2), lf_clean))
        return _report("v13", "journal replay consistent + zero re-rows", ok,
                       "rc0, settled row reused, no duplicate row", [detail])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _journal_vector_diverge():
    """v14: fresh red against a settled green row = PH-C9-REPLAY-DIVERGE, no append."""
    tmp = tempfile.mkdtemp(prefix="rwf_spec_selftest_")
    try:
        spec_path = os.path.join(tmp, "spec.json")
        obj = _mini_wave()
        obj["phases"][0]["seats"][0]["ask_template"] = \
            "Freeze the intake ledger as of 20991231."
        data = json.dumps(obj, ensure_ascii=True, sort_keys=True).encode("utf-8")
        with open(spec_path, "wb") as handle:
            handle.write(data)
        digest = _sha256_hex(data)
        journal_path = os.path.join(tmp, "journal.jsonl")
        settled = {"step_id": "s1", "spec_sha256": digest,
                   "result_ref": "spec.json#GREEN", "verdict": "pass"}
        with open(journal_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(settled, ensure_ascii=True) + "\n")
        rc, reds = validate_file(spec_path, journal_path=journal_path,
                                 step_id="s2")
        diverge = any(r.code == "PH-C9-REPLAY-DIVERGE" for r in reds)
        rows = _journal_rows(journal_path)
        ok = rc == RC_RED and diverge and len(rows) == 1
        detail = ("rc=%d diverge=%s rows=%d" % (rc, diverge, len(rows)))
        return _report("v14", "journal replay divergence caught, nothing appended",
                       ok, "rc1 with PH-C9-REPLAY-DIVERGE, journal untouched",
                       [detail] + [r.line() for r in reds])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _spec_red_vector_malformed():
    """v15 (negative form): malformed spec bytes reject as a spec red
    (PH-C7-JSONPARSE at <root>), never a tool fault; no journal row is
    appended (the red is returned before the journal leg runs)."""
    tmp = tempfile.mkdtemp(prefix="rwf_spec_selftest_")
    try:
        spec_path = os.path.join(tmp, "spec.json")
        with open(spec_path, "wb") as handle:
            handle.write(b"{not valid json")
        journal_path = os.path.join(tmp, "journal.jsonl")
        rc, reds = validate_file(spec_path, journal_path=journal_path,
                                 step_id="s1")
        hit = any(r.code == "PH-C7-JSONPARSE" and r.field == "<root>"
                  for r in reds)
        rows = _journal_rows(journal_path)
        ok = rc == RC_RED and hit and len(rows) == 0
        detail = "rc=%d jsonparse=%s rows=%d" % (rc, hit, len(rows))
        return _report("v15", "malformed spec bytes reject as a red, "
                       "journal untouched", ok,
                       "rc1 with PH-C7-JSONPARSE field=<root>, no journal "
                       "row", [detail] + [r.line() for r in reds])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_selftest():
    """Run the selftest vectors; rc0 iff every vector passes."""
    results = []
    base = _mini_wave()

    results.append(_expect_green(
        "v01", "valid mini-wave", copy.deepcopy(base)))

    obj = copy.deepcopy(base)
    obj["phases"][1]["seats"][0]["name"] = "intake"
    results.append(_expect_red(
        "v02", "duplicate seat name across phases", obj,
        "PH-E-SEAT-DUP", "phases[1].seats[0].name"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["seats"][0]["ask_template"] = \
        "Freeze the intake ledger as of 20991231 and summarize."
    results.append(_expect_red(
        "v03", "volatile timestamp in ask_template", obj,
        "PH-C9-VOLATILE", "phases[0].seats[0].ask_template"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["seats"][0]["ask_template"] = \
        "Attach the run dwfrun-3fa17b02 to every receipt line."
    results.append(_expect_red(
        "v04", "volatile run-id in ask_template", obj,
        "PH-C9-VOLATILE", "phases[0].seats[0].ask_template"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["seats"][0]["ask_template"] = \
        "Round 3: fix whatever the gate rejected and resubmit."
    results.append(_expect_red(
        "v05", "volatile round counter in ask_template", obj,
        "PH-C9-VOLATILE", "phases[0].seats[0].ask_template"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["gates"][0]["cmd"] = \
        "python -I tools/json_check.py out/intake.json"
    results.append(_expect_red(
        "v06", "gate cmd given as a shell string", obj,
        "PH-C7-GATE-CMD-NOTARGV", "phases[0].gates[0].cmd"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["join"] = "barrier"
    results.append(_expect_red(
        "v07", "join value outside the enum", obj,
        "PH-E-JOIN-ENUM", "phases[0].join"))

    tmp = tempfile.mkdtemp(prefix="rwf_spec_selftest_")
    try:
        obj = copy.deepcopy(base)
        obj["plugins"]["receipt_adjudicator"] = [os.path.join(tmp, "ghost.py")]
        results.append(_expect_red(
            "v08", "plugin path-like entry missing on disk", obj,
            "PH-C7-PLUGIN-ENTRY", "plugins.receipt_adjudicator[0]"))
        real = os.path.join(tmp, "real.py")
        with open(real, "w", encoding="utf-8") as handle:
            handle.write("# plugin script stub\n")
        obj = copy.deepcopy(base)
        obj["plugins"]["receipt_adjudicator"] = [real]
        results.append(_expect_green(
            "v09", "plugin path-like entry exists on disk", obj))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    obj = copy.deepcopy(base)
    obj["holes"] = [{"name": "carrier-note"}]
    results.append(_expect_red(
        "v10", "hole entry missing type", obj,
        "PH-E-HOLE-SHAPE", "holes[0].type"))

    obj = copy.deepcopy(base)
    obj["wavelength"] = "extra"
    results.append(_expect_red(
        "v11", "unknown top-level key", obj,
        "PH-C7-ROOT-UNKNOWNKEY", "<root>.wavelength"))

    obj = copy.deepcopy(base)
    obj["phases"][0]["seats"][0]["owner_file"] = "work/\u6458\u8981.md"
    results.append(_expect_red(
        "v12", "owner_file with non-ASCII basename", obj,
        "PH-D-OWNERFILE-ASCII", "phases[0].seats[0].owner_file"))

    results.append(_journal_vector_consistent())
    results.append(_journal_vector_diverge())
    results.append(_spec_red_vector_malformed())

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


def _cmd_validate(args):
    rc, reds = validate_file(args.spec, journal_path=args.journal,
                             step_id=args.step_id)
    for red in reds:
        print(red.line())
    if rc == RC_GREEN:
        print("GREEN %s %s" % (SPEC_KIND, os.path.basename(args.spec)))
    return rc


def _cmd_selftest(_args):
    return run_selftest()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="rwf-wave/1 declarative wave spec validator "
                    "(pure stdlib; validates specs, never executes gates)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_validate = sub.add_parser("validate", help="validate one spec JSON file")
    p_validate.add_argument("spec", help="path to the wave spec JSON file")
    p_validate.add_argument(
        "--journal", default=None,
        help="append-only journal JSONL (rows: step_id, spec_sha256, "
             "result_ref, verdict)")
    p_validate.add_argument(
        "--step-id", default=None,
        help="step identity carried on the journal row (required with --journal)")
    p_validate.set_defaults(func=_cmd_validate)
    p_selftest = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector passes")
    p_selftest.set_defaults(func=_cmd_selftest)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
