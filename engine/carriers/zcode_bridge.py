#!/usr/bin/env python3
# -*- coding: ascii -*-
"""carrier face: zcode_bridge -- the seat-driver bridge (engine face: carriers.zcode_bridge).

Carrier contract (the openness interface)
-----------------------------------------
A carrier face serves a wave's seats without the runner knowing anything
about how.  This module carries BOTH binding surfaces:

  1. The carrier contract every third-party carrier implements:

         load(context)    -> dispatch packets   (list of dicts, pure)
         collect(context) -> receipts           (list of dicts)

  2. The runner binding consumed by rwf_run._resolve_carrier (registered
     plugin first: engine/plugins/carrier.py; built-in fallback:
     engine/carriers/dry_run.py):

         CARRIER_NAMES          tuple of face names served
         run_seat(entry)        -> one disposition dict per seat

The spawn driver (the ask's named contract)
-------------------------------------------
This face is the bridge between engine seat packets and the ZCode host:

    spawn(packets, wave_id, spool_dir=None, template_path=None)
        -> (wrapper_path, summary, reds)

``packets`` are seat packets, one per seat, strict shape:

    {"seat":     non-empty str, ^[A-Za-z0-9][A-Za-z0-9._-]*$,
     "ask_path": non-empty str, path of an EXISTING rendered ask file,
     "phase":    optional non-empty str}

``context_to_packets(context)`` derives them from a validated context
(the optional seat ``ask`` field carries the ask file PATH here --
paths-not-contents; a seat without ``ask`` cannot be spawned and is red).

spawn renders engine/templates/wrapper-template.dwf.ts (placeholder
contract below) into ``<spool>/wrapper-<wave_id>.dwf.ts`` and returns the
path.  It is a mechanical renderer, idempotent by content: byte-identical
renders write nothing; a file already at the target path with different
bytes is red PH-C9-WRAPPER-CONFLICT and is never overwritten.

Honest boundary (registered, not hidden)
----------------------------------------
The wrapper is HOST-LAUNCHED ONLY.  The engine cannot self-launch it:
spawn() writes the file and returns the path, and that is the whole launch
surface this face has.  Launching is the operator's or the host's act
(CreateWorkflow on the emitted .dwf.ts).  Nothing in this module spawns a
process, hides the boundary, or fabricates an execution; run_seat settles
a seat whose wrapper has not been host-launched and whose receipt packet
has not landed as honest "skipped-honest", never as executed.

Template placeholder contract (wrapper-template.dwf.ts)
-------------------------------------------------------
    @@WAVE_ID@@      wave id (grammar-checked like the spec face)
    @@SPOOL_DIR@@    absolute forward-slash spool dir for typed writes
    @@RUBRIC_VER@@   PRM rubric version carried into feedback rows
    @@SEAT_ARRAY@@   JSON array of {seat, ask_path, phase} literals

Each placeholder must occur exactly once in the template; a render that
leaves any @@ token behind is red.  Screens on every render (fail-loud,
no write on any hit):

    volatile   the three families of the spec face (timestamp 20xxxxxx /
               ISO date, dwfrun-/run# ids, round counters) over the
               RENDERED bytes -- so a wave id, spool path or ask path that
               carries a date-like token reds here, loudly;
    structural no import/export lines, no wall-clock reads, no random
               sources, no loader calls, no process object, no bare fs
               object, no bare fetch, no world.run test probe, zero
               odd-double-quote lines, ASCII bytes.  The TS-language
               families skip the template's WRITER_PY block (python source
               in a template literal); volatile and odd-quote screens stay
               whole-file.

What the emitted wrapper does (when the host launches it)
---------------------------------------------------------
For each seat packet: one official subagent ask (agent/ask facade; the ask
carries the step-zero header and the ask file path), then, per seat, one
deterministic writer pass (world.run python -I) that appends to the spool:

  - the strict 3-key receipt packet {seat, state, evidence} at the spool
    TOP level, content-addressed name zcode-<seat>-<sha12>.json (state
    PASS only when the seat returned ok AND a non-empty standards field --
    the step-zero law; standards empty means void ticket, state FAIL);
  - the typed result <spool>/results/<seat>.receipt.json
    (schema zcode-seat-result/2, carrying ask_sha256 -- the sha256 of the
    ask file bytes the wrapper hashed at launch, the deterministic run_seat
    pairing key; zcode-seat-result/1 rows without ask_sha256 stay valid
    legacy records, pairing-unavailable; harvested by the runner stage-5b
    family *.receipt.json, paths only);
  - one nine-field PRM feedback row appended to
    <spool>/prm-feedback.jsonl (first-hand feedback law: every face
    experience lands a row; kind worked on PASS, broken otherwise).

collect: ingest, settle, relay
------------------------------
collect(context) is one ingest pass, per spool:

  1. read every top-level *.json receipt packet (the shared strict shape);
  2. ingest each well-formed packet idempotently by the sha256 of its raw
     bytes into the driver ledger _zcode_bridge_ledger.jsonl -- this is
     the seat settlement record (a sha already settled is skipped,
     zero re-rows; a malformed packet is red and never settles);
  3. read <spool>/results/*.json typed results (strict key set,
     schema zcode-seat-result/1); malformed ones are red, named by field;
  4. relay the spool PRM feedback rows (prm-feedback.jsonl) into the
     engine feedback journal: default
     <engine>/journal/<wave_id>.feedback.jsonl, or the context's optional
     feedback_path; nine-key rows validated against the engine
     vocabulary (five-class kind, call_point registry) before the
     append; a byte-identical row is never appended twice;
  5. return the receipt records plus a summary (settled seats, missing
     seats, typed results, feedback counts, wrapper presence).

Context contract (strict shape)
-------------------------------
    {
      "wave_id":       non-empty string, ^[a-z0-9][a-z0-9._-]*$,
      "wave_version":  non-empty string,
      "shared":        non-empty path string or null,
      "seats":         [ seat... ]  (possibly empty),
      "spool_dir":     optional non-empty path string,
      "feedback_path": optional non-empty path string (engine default
                       when absent)
    }
    seat = {"name":  non-empty string, ^[A-Za-z0-9][A-Za-z0-9._-]*$,
            "kind":  "model" | "mechanical"  (optional; missing = "model"),
            "phase": optional non-empty string,
            "ask":   optional non-empty string (ask file PATH for spawn)}

Unknown keys anywhere are red; seat names are unique within the context.

Journal contract (append-only; resume = replay of settled entries)
------------------------------------------------------------------
With --journal PATH --step-id ID, one JSONL row is appended per collect:

    {"step_id": ..., "content_sha256": <hex>, "result_ref": ..., "verdict": ...}

  - ``content_sha256`` covers the full input state: canonical context
    bytes, the sorted ``name:sha256`` lines of every packet found this
    pass, and the sorted ledger sha set AS OF PASS START; the verdict is
    a pure function of that state, so replay is decidable;
  - rows are only ever appended; replay divergence (same sha, different
    verdict) is red PH-C9-REPLAY-DIVERGE, nothing appended; a
    byte-identical row is never appended twice;
  - carrier journals are SEPARATE volumes from the runner journal; give
    --journal a carrier-owned file.

Pathology registry (family prefixes, shared with the engine faces)
------------------------------------------------------------------
    PH-C7-*  misplaced or unknown shape (strict key sets, placeholder or
             structural faults of the template/render).
    PH-C9-*  replay or conflict faults (wrapper conflict, replay
             divergence).
    PH-E-*   enum / value faults (bad grammar, unknown state, duplicate
             seat).
    PH-D-*   engine discipline faults (non-ASCII names, non-ASCII render).

Red line format (two-form signature)
------------------------------------
    RED <code> field=<dotted-path> :: <human form>
Every red found is printed; none is suppressed (full listing, no half
report).

Exit codes
----------
    0  green (no reds)
    1  red (all red lines printed; nothing raised)
    2  tool-side fault: bad usage, unreadable context/journal/ledger, an
       explicit spool_dir that does not exist, a missing template.
       Faults print "FAULT ..." on stderr and never masquerade as reds.
       Malformed context bytes are a red (the artifact failed), not a
       fault.

Pure stdlib: no third-party dependency, no network, no subprocess (the
wrapper's own world.run calls execute on the HOST after a host launch;
this face never spawns anything).
"""

import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

FACE = "carriers.zcode_bridge"
CARRIER_NAME = "zcode_bridge"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

CARRIER_NAMES = ("zcode-bridge", "zcode_bridge")

CONTEXT_KEYS = ("wave_id", "wave_version", "shared", "seats")
CONTEXT_OPT_KEYS = ("spool_dir", "feedback_path")
SEAT_KEYS = ("name",)
SEAT_OPT_KEYS = ("kind", "phase", "ask")
PACKET_KEYS = ("seat", "state", "evidence")
DISPATCH_KEYS = ("seat", "kind", "action", "detail", "carrier")
SPAWN_PACKET_KEYS = ("seat", "ask_path")
SPAWN_PACKET_OPT_KEYS = ("phase",)
LEDGER_KEYS = ("sha256", "seat", "source")
TYPED_KEYS = ("schema", "seat", "wave_id", "state", "evidence", "standards",
              "packet", "packet_sha256")
TYPED_V2_KEYS = TYPED_KEYS + ("ask_sha256",)
TYPED_SCHEMA = "zcode-seat-result/2"
TYPED_SCHEMA_LEGACY = "zcode-seat-result/1"
ASKSHA_RE = re.compile(r"^[0-9a-f]{64}$")
FEEDBACK_KEYS = ("call_point", "rubric_ver", "kind", "what", "evidence",
                 "suggestion", "seat", "actor", "batch")
FEEDBACK_KINDS = ("worked", "broken", "doc-gap", "missing-feature",
                  "feature-request")
FEEDBACK_CALL_POINTS = ("prm_pack", "prm_route", "prm_score", "prm_ledger",
                        "blind-judge", "L0-mechanical", "mcp-install", "other")

WAVE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
SEAT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

STATE_REGISTRY = ("PASS", "FAIL", "SKIPPED-honest")
KIND_REGISTRY = ("model", "mechanical")

LEDGER_NAME = "_zcode_bridge_ledger.jsonl"
FEEDBACK_SPOOL_NAME = "prm-feedback.jsonl"
RESULTS_DIRNAME = "results"
WRAPPER_SUFFIX = ".dwf.ts"
DISPATCH_ACTION = "host-launch-wrapper"
JOURNAL_KEYS = ("step_id", "content_sha256", "result_ref", "verdict")
VERDICTS = ("pass", "red")

TEMPLATES_SUBDIR = os.path.join("templates", "wrapper-template.dwf.ts")
DEFAULT_RUBRIC_VER = "R-PRM-1.3"

PLACEHOLDERS = ("@@WAVE_ID@@", "@@SPOOL_DIR@@", "@@RUBRIC_VER@@",
                "@@SEAT_ARRAY@@")

# Volatile families: same three forms the spec face screens ask_template
# with (rwf_spec.py TS_RE / RUNID_RE / COUNTER_RE; the CJK round form is
# matched via \u escapes so this file stays ASCII).
TS_RE = re.compile(r"\b20\d{6}\b|\b20\d{2}-\d{2}-\d{2}\b")
RUNID_RE = re.compile(r"\bdwfrun-[0-9a-f]{6,}\b|\brun[# ]?\d{4,}\b",
                      re.IGNORECASE)
COUNTER_RE = re.compile(
    r"\b(?:round|attempt|iter|rev)[ -]?\d+\b|\u7b2c\d+\u8f6e", re.IGNORECASE)
VOLATILE_FAMILIES = (("timestamp", TS_RE), ("run-id", RUNID_RE),
                     ("counter", COUNTER_RE))

# Structural screen families over the rendered wrapper (line-based).
STRUCT_LINE_CHECKS = (
    ("import", re.compile(r"^\s*import\s", re.MULTILINE)),
    ("export", re.compile(r"^\s*export\s", re.MULTILINE)),
    ("datenow", re.compile(r"Date\.now")),
    ("mathrandom", re.compile(r"Math\.random")),
    ("require", re.compile(r"require\(")),
    ("process", re.compile(r"process\.")),
    ("fs", re.compile(r"\bfs\.")),
    ("fetch", re.compile(r"(?<![.A-Za-z])fetch\(")),
    ("worldtest", re.compile(r'world\.run\("test"')),
)


def _fault(message):
    sys.stderr.write("FAULT %s\n" % message)
    sys.exit(RC_FAULT)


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


def _needs(reds, cond, code, field, human):
    if not cond:
        _add(reds, code, field, human)
    return cond


def _clip(text, limit=48):
    text = " ".join(str(text).split())
    text = text.replace("::", ":")
    if len(text) > limit:
        text = text[:limit] + "..."
    return text


def _is_str(value):
    return isinstance(value, str)


def _nonempty_str(value):
    return _is_str(value) and value != ""


def _ascii(text):
    return all(ord(ch) < 128 for ch in text)


def _strict_keys(reds, obj, required, optional, prefix, field):
    """C7 strict shape: missing required keys and unknown keys are both red."""
    for key in required:
        if key not in obj:
            _add(reds, prefix + "-MISSINGKEY", "%s.%s" % (field, key),
                 "required key is missing")
    for key in obj:
        if key not in required and key not in optional:
            _add(reds, prefix + "-UNKNOWNKEY", "%s.%s" % (field, key),
                 "unknown key under %s (strict shape: the contract fixes the "
                 "key set)" % field)


def canonical_bytes(obj):
    """Canonical JSON bytes: sorted keys, ASCII, tight separators."""
    return json.dumps(obj, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":")).encode("ascii")


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def engine_dir():
    """The engine tree this face lives under."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def default_template_path():
    """engine/templates/wrapper-template.dwf.ts next to this file."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", TEMPLATES_SUBDIR.replace("/", os.sep))


def default_spool_dir(wave_id):
    """engine/spool/<wave-id>/ resolved from this file's own location."""
    return os.path.join(engine_dir(), "spool", wave_id)


def default_feedback_path(wave_id):
    """engine/journal/<wave-id>.feedback.jsonl (the engine sink volume)."""
    return os.path.join(engine_dir(), "journal",
                        "%s.feedback.jsonl" % wave_id)


def resolve_spool_dir(context):
    """Spool dir from the context, or the engine default for the wave."""
    given = context.get("spool_dir")
    if _nonempty_str(given):
        return given
    return default_spool_dir(context["wave_id"])


# ------------------------------------------------------------------ context


def validate_context(context):
    """Validate one decoded context object; return the red list."""
    reds = []
    if not _needs(reds, isinstance(context, dict), "PH-C7-CONTEXT-NOTOBJ",
                  "<context>", "context must be a JSON object"):
        return reds
    _strict_keys(reds, context, CONTEXT_KEYS, CONTEXT_OPT_KEYS,
                 "PH-C7-CONTEXT", "<context>")
    wave_id = context.get("wave_id")
    if _needs(reds, _nonempty_str(wave_id), "PH-E-WAVE-ID", "wave_id",
              "wave_id must be a non-empty string"):
        if not WAVE_ID_RE.match(wave_id):
            _add(reds, "PH-E-WAVE-ID", "wave_id",
                 "wave_id %r violates the grammar %s"
                 % (_clip(wave_id), WAVE_ID_RE.pattern))
    _needs(reds, _nonempty_str(context.get("wave_version")),
           "PH-E-WAVE-VERSION", "wave_version",
           "wave_version must be a non-empty string")
    shared = context.get("shared")
    if "shared" in context and shared is not None:
        _needs(reds, _nonempty_str(shared), "PH-E-SHARED-TYPE", "shared",
               "shared must be a non-empty path string or null, got %r"
               % _clip(shared))
    seats = context.get("seats")
    if _needs(reds, isinstance(seats, list), "PH-C7-SEATS-NOTLIST", "seats",
              "seats must be an array (possibly empty)"):
        seen = {}
        for i, seat in enumerate(seats):
            field = "seats[%d]" % i
            if not _needs(reds, isinstance(seat, dict), "PH-C7-SEAT-NOTOBJ",
                          field, "seat must be a JSON object"):
                continue
            _strict_keys(reds, seat, SEAT_KEYS, SEAT_OPT_KEYS,
                         "PH-C7-SEAT", field)
            name = seat.get("name")
            if _needs(reds, _nonempty_str(name), "PH-E-SEAT-NAME",
                      field + ".name", "seat name must be a non-empty string"):
                if not SEAT_NAME_RE.match(name):
                    if not _ascii(name):
                        _add(reds, "PH-D-SEAT-NAME-ASCII", field + ".name",
                             "seat name %r is not ASCII (engine discipline: "
                             "ASCII filenames)" % _clip(name))
                    else:
                        _add(reds, "PH-E-SEAT-NAME-GRAMMAR", field + ".name",
                             "seat name %r violates the grammar %s (bad "
                             "grammar is a PH-E value fault; PH-D is the "
                             "non-ASCII discipline face)"
                             % (_clip(name), SEAT_NAME_RE.pattern))
                if name in seen:
                    _add(reds, "PH-E-SEAT-DUP", field + ".name",
                         "seat name %r is not unique in the context; first "
                         "bound at %s" % (name, seen[name]))
                else:
                    seen[name] = field
            kind = seat.get("kind")
            if kind is not None and kind not in KIND_REGISTRY:
                _add(reds, "PH-E-SEAT-KIND", field + ".kind",
                     "seat kind must be one of %s or omitted (missing = "
                     "'model'), got %r" % (str(KIND_REGISTRY), _clip(kind)))
            for opt in ("phase", "ask"):
                if seat.get(opt) is not None:
                    _needs(reds, _nonempty_str(seat.get(opt)),
                           "PH-E-SEAT-" + opt.upper(), field + "." + opt,
                           "seat %s must be a non-empty string when present"
                           % opt)
    for opt in ("spool_dir", "feedback_path"):
        if context.get(opt) is not None:
            _needs(reds, _nonempty_str(context.get(opt)),
                   "PH-E-%s-TYPE" % opt.upper(), opt,
                   "%s must be a non-empty path string when present" % opt)
    return reds


def read_spool(spool_dir):
    """Read every top-level *.json packet on the spool.

    Returns (packets, reds); readers never create the spool dir.  The
    driver ledger (leading underscore) is not a packet.
    """
    packets = []
    reds = []
    if not os.path.isdir(spool_dir):
        return packets, reds
    for name in sorted(os.listdir(spool_dir)):
        if not name.endswith(".json") or name.startswith("_"):
            continue
        path = os.path.join(spool_dir, name)
        if not os.path.isfile(path):
            continue
        if not _ascii(name):
            _add(reds, "PH-D-SPOOL-FILENAME-ASCII", "spool.%s" % name,
                 "packet file name is not ASCII (engine discipline: ASCII "
                 "filenames)")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            _add(reds, "PH-C7-PACKET-UNREADABLE", "spool.%s" % name,
                 "packet file unreadable: %s" % exc)
            continue
        digest = _sha256_hex(raw)
        record = None
        try:
            obj = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            _add(reds, "PH-C7-PACKET-JSONPARSE", "spool.%s" % name,
                 "packet bytes are not valid UTF-8 JSON: %s" % exc)
        else:
            if not isinstance(obj, dict):
                _add(reds, "PH-C7-PACKET-NOTOBJ", "spool.%s" % name,
                     "packet must be a JSON object, got %s"
                     % type(obj).__name__)
            else:
                _strict_keys(reds, obj, PACKET_KEYS, (), "PH-C7-PACKET",
                             "spool.%s" % name)
                if all(_nonempty_str(obj.get(key)) for key in PACKET_KEYS):
                    if obj["state"] not in STATE_REGISTRY:
                        _add(reds, "PH-E-PACKET-STATE",
                             "spool.%s.state" % name,
                             "packet state %r is not in the registry %s"
                             % (_clip(obj["state"]), str(STATE_REGISTRY)))
                    else:
                        record = {"seat": obj["seat"], "state": obj["state"],
                                  "evidence": obj["evidence"]}
        packets.append({"name": name, "path": path, "raw": raw,
                        "sha256": digest, "record": record})
    return packets, reds


# ------------------------------------------------------- carrier contract


def load(context):
    """Carrier contract: load(context) -> dispatch packets.

    One dispatch packet per seat: the action names what the host must do
    for this seat (the wrapper is emitted by spawn and launched by the
    host; the engine never launches it).  Pure: nothing written.
    """
    reds = validate_context(context)
    packets = []
    if reds:
        return packets, reds
    for seat in context["seats"]:
        kind = seat.get("kind") if seat.get("kind") in KIND_REGISTRY \
            else "model"
        packets.append({
            "seat": seat["name"], "kind": kind,
            "action": DISPATCH_ACTION,
            "detail": ("the wrapper wrapper-%s.dwf.ts is rendered by spawn "
                       "and launched by the host; the engine cannot "
                       "self-launch it (registered, not hidden)"
                       % context["wave_id"]),
            "carrier": CARRIER_NAME,
        })
    return packets, reds


def context_to_packets(context):
    """Derive spawn packets from a validated context.

    The optional seat ``ask`` field carries the ask file PATH here
    (paths-not-contents).  Returns (packets, reds): a seat without an ask
    path, or whose ask path is not an existing file, is red.
    """
    reds = []
    packets = []
    for i, seat in enumerate(context.get("seats", [])):
        field = "seats[%d]" % i
        ask_path = seat.get("ask")
        if not _nonempty_str(ask_path):
            _add(reds, "PH-C7-SPAWN-ASKPATH", field + ".ask",
                 "seat %r carries no ask path; spawn needs the rendered ask "
                 "file path (paths-not-contents)" % seat.get("name"))
            continue
        if not os.path.isfile(ask_path):
            _add(reds, "PH-C7-SPAWN-ASKPATH", field + ".ask",
                 "ask path %r is not an existing file" % _clip(ask_path, 64))
            continue
        packet = {"seat": seat["name"], "ask_path": ask_path}
        if _nonempty_str(seat.get("phase")):
            packet["phase"] = seat["phase"]
        packets.append(packet)
    return packets, reds


def validate_spawn_packets(packets):
    """Strict shape check for spawn packets; returns the red list."""
    reds = []
    if not _needs(reds, isinstance(packets, list), "PH-C7-SPAWN-NOTLIST",
                  "packets", "packets must be an array"):
        return reds
    seen = {}
    for i, packet in enumerate(packets):
        field = "packets[%d]" % i
        if not _needs(reds, isinstance(packet, dict), "PH-C7-SPAWN-NOTOBJ",
                      field, "spawn packet must be a JSON object"):
            continue
        _strict_keys(reds, packet, SPAWN_PACKET_KEYS, SPAWN_PACKET_OPT_KEYS,
                     "PH-C7-SPAWN-PACKET", field)
        name = packet.get("seat")
        if _needs(reds, _nonempty_str(name), "PH-E-SPAWN-SEAT",
                  field + ".seat", "spawn packet seat must be a non-empty "
                  "string"):
            if not SEAT_NAME_RE.match(name):
                if not _ascii(name):
                    _add(reds, "PH-D-SEAT-NAME-ASCII", field + ".seat",
                         "seat name %r is not ASCII (ASCII filenames)"
                         % _clip(name))
                else:
                    _add(reds, "PH-E-SEAT-NAME-GRAMMAR", field + ".seat",
                         "seat name %r violates the grammar %s (bad grammar "
                         "is a PH-E value fault; PH-D is the non-ASCII "
                         "discipline face)"
                         % (_clip(name), SEAT_NAME_RE.pattern))
            if name in seen:
                _add(reds, "PH-E-SEAT-DUP", field + ".seat",
                     "seat name %r is not unique; first bound at %s"
                     % (name, seen[name]))
            else:
                seen[name] = field
        ask_path = packet.get("ask_path")
        if _needs(reds, _nonempty_str(ask_path), "PH-C7-SPAWN-ASKPATH",
                  field + ".ask_path",
                  "spawn packet must carry the ask file path"):
            if not os.path.isfile(ask_path):
                _add(reds, "PH-C7-SPAWN-ASKPATH", field + ".ask_path",
                     "ask path %r is not an existing file"
                     % _clip(ask_path, 64))
        phase = packet.get("phase")
        if phase is not None:
            _needs(reds, _nonempty_str(phase), "PH-E-SPAWN-PHASE",
                   field + ".phase", "phase must be a non-empty string "
                   "when present")
    return reds


def _volatile_hits(text):
    """The three volatile families over rendered text; returns hit labels."""
    hits = []
    for label, rx in VOLATILE_FAMILIES:
        for match in rx.finditer(text):
            hits.append('%s "%s"' % (label, _clip(match.group(0), 32)))
    return hits


def _struct_hits(text):
    """The structural screen over rendered text; returns (family, line) hits.

    The TS-language families (import/export/loader/object/network) do not
    apply inside the template's WRITER_PY block: that block is python
    source inside a template literal, and its own ``import`` line is
    legitimate.  The volatile and odd-quote screens stay whole-file.
    """
    hits = []
    block_span = None
    marker = "const WRITER_PY = `"
    start = text.find(marker)
    if start >= 0:
        end = text.find("`;", start)
        if end >= 0:
            block_span = (text.count("\n", 0, start) + 1,
                          text.count("\n", 0, end) + 1)
    for family, rx in STRUCT_LINE_CHECKS:
        for match in rx.finditer(text):
            lineno = text.count("\n", 0, match.start()) + 1
            if block_span and block_span[0] <= lineno <= block_span[1]:
                continue
            hits.append("%s:line %d" % (family, lineno))
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.count('"') % 2 == 1:
            hits.append("odd-quote:line %d" % lineno)
    return hits


def _substitute(template, wave_id, spool_dir, rubric_ver, seats, reds):
    """Fill the four placeholders; red on a template that fails the count."""
    rendered = template
    seat_array = json.dumps(seats, ensure_ascii=True, sort_keys=True,
                            separators=(",", ":"))
    fills = {"@@WAVE_ID@@": wave_id, "@@SPOOL_DIR@@": spool_dir,
             "@@RUBRIC_VER@@": rubric_ver, "@@SEAT_ARRAY@@": seat_array}
    for token, value in fills.items():
        count = rendered.count(token)
        if count != 1:
            _add(reds, "PH-C7-TEMPLATE-PLACEHOLDER", "template",
                 "placeholder %s occurs %d time(s) in the template (the "
                 "contract fixes exactly one)" % (token, count))
            return None
        rendered = rendered.replace(token, value)
    if "@@" in rendered:
        _add(reds, "PH-C7-PLACEHOLDER-LEFT", "render",
             "an @@ token survived substitution: %s" % _clip(rendered[
                 rendered.index("@@"):rendered.index("@@") + 24]))
        return None
    return rendered


def spawn(packets, wave_id, spool_dir=None, template_path=None):
    """Spawn driver: seat packets -> wrapper path.

    Renders the template into <spool>/wrapper-<wave-id>.dwf.ts after the
    volatile and structural screens; idempotent by content; never
    overwrites a conflicting file.  Returns (wrapper_path, summary, reds).
    The wrapper is HOST-LAUNCHED ONLY -- this face returns a path, it
    never launches (registered, not hidden).
    """
    reds = validate_spawn_packets(packets)
    if reds:
        return None, {}, reds
    if not _nonempty_str(wave_id) or not WAVE_ID_RE.match(wave_id):
        _add(reds, "PH-E-WAVE-ID", "wave_id",
             "wave_id %r violates the grammar %s"
             % (_clip(wave_id), WAVE_ID_RE.pattern))
        return None, {}, reds
    if not _ascii(wave_id) or any(ch in wave_id for ch in "\\/:*?\"<>|"):
        _add(reds, "PH-D-WRAPPER-NAME", "wave_id",
             "wave_id %r is not a safe ASCII filename" % _clip(wave_id))
        return None, {}, reds
    resolved_template = template_path or default_template_path()
    if not os.path.isfile(resolved_template):
        _fault("wrapper template not found: %s" % resolved_template)
    try:
        with open(resolved_template, "r", encoding="ascii") as handle:
            template = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        _fault("wrapper template unreadable or non-ASCII: %s" % exc)
    spool = spool_dir if _nonempty_str(spool_dir) \
        else default_spool_dir(wave_id)
    spool_abs = os.path.abspath(spool).replace("\\", "/")
    seats = []
    for packet in packets:
        seats.append({"seat": packet["seat"],
                      "ask_path": os.path.abspath(packet["ask_path"])
                      .replace("\\", "/"),
                      "phase": packet.get("phase") or ""})
    rendered = _substitute(template, wave_id, spool_abs,
                           DEFAULT_RUBRIC_VER, seats, reds)
    if rendered is None:
        return None, {}, reds
    hits = _volatile_hits(rendered)
    for hit in hits:
        _add(reds, "PH-C9-VOLATILE", "render",
             "volatile value baked into a replayable wrapper (%s); asks "
             "travel by path and wave ids must not carry date-like tokens"
             % hit)
    for hit in _struct_hits(rendered):
        _add(reds, "PH-C7-STRUCT-LINE", "render",
             "structural screen hit (%s); the wrapper must stay free of "
             "import/export/Date.now/Math.random/require/process/bare "
             "fs/fetch/world.run test and odd-quote lines" % hit)
    if not _ascii(rendered):
        _add(reds, "PH-D-WRAPPER-ASCII", "render",
             "rendered wrapper carries non-ASCII bytes (engine discipline: "
             "ASCII filenames and renders)")
    wrapper_path = os.path.join(spool, "wrapper-%s%s" % (wave_id,
                                                         WRAPPER_SUFFIX))
    written = False
    preexisting = False
    blob = rendered.encode("ascii")
    if os.path.exists(wrapper_path):
        try:
            with open(wrapper_path, "rb") as handle:
                existing = handle.read()
        except OSError as exc:
            _fault("wrapper target unreadable: %s" % exc)
        if existing == blob:
            preexisting = True
        else:
            _add(reds, "PH-C9-WRAPPER-CONFLICT", "wrapper",
                 "a file already sits at %s with different bytes; nothing "
                 "is overwritten (re-render from the same packets is "
                 "byte-identical; changed packets need a changed wave or "
                 "an emptied spool)" % _clip(wrapper_path, 64))
    elif not reds:
        if not os.path.isdir(spool):
            try:
                os.makedirs(spool)
            except OSError as exc:
                _fault("spool dir cannot be created: %s" % exc)
        with open(wrapper_path, "wb") as handle:
            handle.write(blob)
        written = True
    summary = {"wrapper_path": wrapper_path, "wave_id": wave_id,
               "spool_dir": spool, "seats": len(packets),
               "bytes": len(blob), "wrapper_written": written,
               "wrapper_preexisting": preexisting,
               "template": os.path.abspath(resolved_template),
               "launched_by": "host-only (engine cannot self-launch)"}
    return wrapper_path, summary, reds


# ------------------------------------------------------------------ ledger


def ledger_path(spool_dir):
    """The driver's settlement ledger inside the spool dir."""
    return os.path.join(spool_dir, LEDGER_NAME)


def read_ledger(spool_dir):
    """Read the settled sha ledger; [] when absent.

    A ledger that violates the row shape is a FAULT: tool-side state
    written by this face, not a third-party artifact.
    """
    path = ledger_path(spool_dir)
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
                _fault("ledger row %d is not JSON: %s" % (lineno, path))
            if not isinstance(row, dict) or set(row.keys()) != set(LEDGER_KEYS):
                _fault("ledger row %d violates the row contract (exactly %s, "
                       "all non-empty strings): %s"
                       % (lineno, ", ".join(LEDGER_KEYS), path))
            for key in LEDGER_KEYS:
                if not _nonempty_str(row.get(key)):
                    _fault("ledger row %d field %s must be a non-empty "
                           "string: %s" % (lineno, key, path))
            if not re.match(r"^[0-9a-f]{64}$", row["sha256"]):
                _fault("ledger row %d sha256 %r is not 64 lowercase hex: %s"
                       % (lineno, _clip(row["sha256"]), path))
            rows.append(row)
    return rows


def append_ledger(spool_dir, row):
    """Append one ledger row; a byte-identical row is not appended twice."""
    path = ledger_path(spool_dir)
    rows = read_ledger(spool_dir)
    if any(existing == row for existing in rows):
        return False
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, ensure_ascii=True) + "\n")
    return True


# ------------------------------------------------- typed results + feedback


def read_typed_results(spool_dir):
    """Read <spool>/results/*.json typed results; returns (typed, reds).

    zcode-seat-result/2 rows carry ask_sha256 (the run_seat pairing key);
    zcode-seat-result/1 rows stay valid legacy records (no pairing key);
    any other schema is red.  The packet shape at the spool top level is
    frozen elsewhere, so the typed result is the only artifact that can
    bind a landed packet to the ask that produced it.
    """
    typed = []
    reds = []
    resdir = os.path.join(spool_dir, RESULTS_DIRNAME)
    if not os.path.isdir(resdir):
        return typed, reds
    for name in sorted(os.listdir(resdir)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(resdir, name)
        field = "%s.%s" % (RESULTS_DIRNAME, name)
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            _add(reds, "PH-C7-TYPED-UNREADABLE", field,
                 "typed result unreadable: %s" % exc)
            continue
        try:
            obj = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            _add(reds, "PH-C7-TYPED-JSONPARSE", field,
                 "typed result bytes are not valid UTF-8 JSON: %s" % exc)
            continue
        if not isinstance(obj, dict):
            _add(reds, "PH-C7-TYPED-NOTOBJ", field,
                 "typed result must be a JSON object")
            continue
        schema = obj.get("schema")
        if schema == TYPED_SCHEMA:
            _strict_keys(reds, obj, TYPED_V2_KEYS, (), "PH-C7-TYPED", field)
            ask_sha = obj.get("ask_sha256")
            if not _needs(reds, _is_str(ask_sha) and ASKSHA_RE.match(ask_sha),
                          "PH-E-TYPED-ASKSHA", field + ".ask_sha256",
                          "typed result schema %s requires ask_sha256 as 64 "
                          "lowercase hex (the run_seat ask pairing key)"
                          % TYPED_SCHEMA):
                continue
        elif schema == TYPED_SCHEMA_LEGACY:
            # legacy row: valid record, no ask pairing key -- run_seat
            # pairing is unavailable for it and says so in its note.
            _strict_keys(reds, obj, TYPED_KEYS, (), "PH-C7-TYPED", field)
        else:
            _strict_keys(reds, obj, TYPED_KEYS, (), "PH-C7-TYPED", field)
            _add(reds, "PH-E-TYPED-SCHEMA", field + ".schema",
                 "typed result schema %r is not %r (or the legacy %r)"
                 % (_clip(schema), TYPED_SCHEMA, TYPED_SCHEMA_LEGACY))
            continue
        if obj.get("state") not in STATE_REGISTRY:
            _add(reds, "PH-E-TYPED-STATE", field + ".state",
                 "typed result state %r is not in %s"
                 % (_clip(obj.get("state")), str(STATE_REGISTRY)))
            continue
        if not all(_nonempty_str(obj.get(key)) for key in
                   ("schema", "seat", "wave_id", "state", "packet",
                    "packet_sha256")):
            _add(reds, "PH-C7-TYPED-FIELD", field,
                 "typed result identity fields must be non-empty strings "
                 "(standards and evidence may be empty on a FAIL seat -- "
                 "an empty standards field is the void-ticket fact, not a "
                 "shape fault)")
            continue
        typed.append(obj)
    return typed, reds


def read_spool_feedback(spool_dir):
    """Read spool prm-feedback.jsonl rows; returns (rows, reds by line)."""
    rows = []
    reds = []
    path = os.path.join(spool_dir, FEEDBACK_SPOOL_NAME)
    if not os.path.exists(path):
        return rows, reds
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, raw_line in enumerate(handle, 1):
            text = raw_line.strip()
            if not text:
                continue
            field = "%s.line=%d" % (FEEDBACK_SPOOL_NAME, lineno)
            try:
                row = json.loads(text)
            except ValueError as exc:
                _add(reds, "PH-C7-FEEDBACK-JSONPARSE", field,
                     "feedback row is not JSON: %s" % exc)
                continue
            if not isinstance(row, dict) or \
                    set(row.keys()) != set(FEEDBACK_KEYS):
                _add(reds, "PH-C7-FEEDBACK-ROW", field,
                     "feedback row violates the nine-key contract (exactly "
                     "%s)" % ", ".join(FEEDBACK_KEYS))
                continue
            if any(not _nonempty_str(row.get(key)) for key in FEEDBACK_KEYS
                   if key != "suggestion"):
                _add(reds, "PH-C7-FEEDBACK-ROW", field,
                     "feedback fields must be non-empty strings "
                     "(suggestion may be empty on a worked row)")
                continue
            if row["kind"] not in FEEDBACK_KINDS:
                _add(reds, "PH-C7-FEEDBACK-ROW", field + ".kind",
                     "kind %r is outside the five-class vocabulary %s"
                     % (_clip(row["kind"]), str(FEEDBACK_KINDS)))
                continue
            if row["call_point"] not in FEEDBACK_CALL_POINTS:
                _add(reds, "PH-C7-FEEDBACK-ROW", field + ".call_point",
                     "call_point %r is outside %s"
                     % (_clip(row["call_point"]), str(FEEDBACK_CALL_POINTS)))
                continue
            rows.append((field, row))
    return rows, reds


def relay_feedback(spool_dir, context, reds):
    """Relay valid spool feedback rows into the engine feedback journal.

    Default sink: <engine>/journal/<wave-id>.feedback.jsonl; the context's
    optional feedback_path overrides.  Append-only, idempotent: a
    byte-identical row is never appended twice.  Returns (appended, kept).
    """
    rows, spool_reds = read_spool_feedback(spool_dir)
    reds.extend(spool_reds)
    given = context.get("feedback_path")
    sink = given if _nonempty_str(given) \
        else default_feedback_path(context["wave_id"])
    appended = 0
    kept = 0
    existing = []
    if os.path.exists(sink):
        with open(sink, "r", encoding="utf-8") as handle:
            # normalize historical CRLF rows so the byte-identical dedup
            # stays decisive across line-ending history
            existing = [line.rstrip("\r\n") + "\n"
                        for line in handle.readlines()]
    for _field, row in rows:
        line = json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n"
        if line in existing:
            kept += 1
            continue
        parent = os.path.dirname(sink)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(sink, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(line)
        existing.append(line)
        appended += 1
    return appended, kept, sink


# ------------------------------------------------------------------ collect


def collect(context):
    """Carrier contract: collect(context) -> receipts (one ingest pass).

    Settles receipt packets by content sha into the driver ledger, reads
    the typed results, relays the spool PRM feedback rows into the engine
    feedback journal, and returns (receipts, summary, reds).
    """
    reds = validate_context(context)
    if reds:
        return [], {}, reds
    spool_dir = resolve_spool_dir(context)
    explicit = _nonempty_str(context.get("spool_dir"))
    absent = not os.path.isdir(spool_dir)
    if absent and explicit:
        _fault("explicit spool_dir does not exist: %s" % spool_dir)
    packets, spool_reds = read_spool(spool_dir)
    reds.extend(spool_reds)
    settled_rows = read_ledger(spool_dir) if not absent else []
    settled_shas = set(row["sha256"] for row in settled_rows)

    new_ingested = 0
    for packet in packets:
        if packet["record"] is None:
            continue  # malformed: red above, never settled
        if packet["sha256"] in settled_shas:
            continue  # settled: zero re-rows
        row = {"sha256": packet["sha256"],
               "seat": packet["record"]["seat"],
               "source": packet["name"]}
        if append_ledger(spool_dir, row):
            settled_shas.add(packet["sha256"])
            new_ingested += 1

    typed, typed_reds = read_typed_results(spool_dir) if not absent \
        else ([], [])
    reds.extend(typed_reds)

    feedback_appended = 0
    feedback_kept = 0
    feedback_sink = ""
    if not absent:
        feedback_appended, feedback_kept, feedback_sink = \
            relay_feedback(spool_dir, context, reds)

    receipts = []
    for packet in packets:
        if packet["record"] is None:
            continue
        record = dict(packet["record"])
        record["file"] = packet["name"]
        record["sha256"] = packet["sha256"]
        receipts.append(record)

    by_seat = {}
    for record in receipts:
        by_seat.setdefault(record["seat"], []).append(record["sha256"])
    context_seats = [s["name"] for s in context.get("seats", [])
                     if _nonempty_str(s.get("name"))]
    settled_seats = sorted(set(context_seats) & set(by_seat.keys()))
    missing_seats = sorted(set(context_seats) - set(by_seat.keys()))
    by_state = {}
    for record in receipts:
        by_state[record["state"]] = by_state.get(record["state"], 0) + 1
    wrapper_path = os.path.join(spool_dir,
                                "wrapper-%s%s" % (context["wave_id"],
                                                  WRAPPER_SUFFIX))
    summary = {
        "carrier": CARRIER_NAME,
        "wave_id": context["wave_id"],
        "spool_dir": spool_dir,
        "spool_dir_absent": absent,
        "wrapper_path": wrapper_path,
        "wrapper_present": os.path.isfile(wrapper_path),
        "packet_files": len(packets),
        "receipts": len(receipts),
        "by_state": by_state,
        "new_ingested": new_ingested,
        "settled_skipped": len(receipts) - new_ingested,
        "ledger_rows": len(settled_rows) + new_ingested,
        "settled_seats": settled_seats,
        "missing_seats": missing_seats,
        "typed_results": len(typed),
        "typed": typed,
        "feedback_appended": feedback_appended,
        "feedback_kept": feedback_kept,
        "feedback_sink": feedback_sink,
    }
    return receipts, summary, reds


def summarize(receipts, summary):
    """Attach the derived per-seat view to the summary dict."""
    per_seat = {}
    for record in receipts:
        per_seat.setdefault(record["seat"], []).append(record["state"])
    summary["per_seat"] = per_seat
    return summary


# ------------------------------------------------------------ runner binding


def _spool_from_ask_path(ask_path):
    """Spool dir derived from an ask staged under <spool>/asks/."""
    if not _nonempty_str(ask_path):
        return None
    asks_dir = os.path.dirname(os.path.abspath(ask_path))
    return os.path.dirname(asks_dir)


def _ask_file_sha256(ask_path):
    """sha256 over the ask file bytes as they sit on disk -- the one
    quantity both the wrapper writer (hashes at launch) and this face
    (hashes at poll) see.  None when unreadable."""
    if not _nonempty_str(ask_path):
        return None
    try:
        with open(ask_path, "rb") as handle:
            return _sha256_hex(handle.read())
    except OSError:
        return None


def _packet_mtime(path):
    """Packet mtime for the deterministic ordering; 0.0 when stat fails
    (an unreadable packet sorts oldest and never wins the pick)."""
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def run_seat(entry):
    """Runner binding: poll the spool once for this seat's packet.

    Settlement is deterministic and ask-bound -- never hits[0] by
    content-sha order:

      1. ask pairing: a typed result (schema zcode-seat-result/2) whose
         ask_sha256 equals the sha256 of the on-disk ask file names the
         exact landed packet.  The entry's pinned ask_sha256 predates any
         ask_transform hook append, so the on-disk bytes are the shared
         quantity; the entry pin is surfaced in the note for divergence.
         Several records pair -> newest packet mtime wins and the note
         names the ambiguity.
      2. freshness rule (no pairing record): a packet whose mtime is
         older than the ask file's predates this ask and is NEVER settled
         -- a stale packet must not fake "executed".  Among packets newer
         than the ask file the newest mtime wins and the note names the
         pick and the candidate count.
      3. nothing lands (or the ask file is unreadable so nothing can be
         proven) -> honest "skipped-honest": the wrapper is host-launched
         only, the engine cannot self-launch it, so without a landed
         packet nothing ran.  Never raises.
    """
    seat_name = entry.get("seat.name") if isinstance(entry, dict) else None
    ask_path = entry.get("ask_path") if isinstance(entry, dict) else None
    entry_sha = entry.get("ask_sha256") if isinstance(entry, dict) else None
    spool_dir = _spool_from_ask_path(ask_path)
    note = ("zcode bridge: no spool derivable (ask_path %s); the wrapper is "
            "host-launched only, so nothing ran and nothing is fabricated"
            % (ask_path if _nonempty_str(ask_path) else "<unset>"))
    if _nonempty_str(spool_dir):
        packets, reds = read_spool(spool_dir)
        hits = [p for p in packets
                if p["record"] is not None and p["record"]["seat"] == seat_name]
        if hits:
            ask_sha = _ask_file_sha256(ask_path)
            ask_mtime = None
            if ask_sha is not None:
                try:
                    ask_mtime = os.path.getmtime(ask_path)
                except OSError:
                    ask_mtime = None
            typed_records, typed_reds = read_typed_results(spool_dir)
            boundary = ("the bridge executed nothing itself -- the "
                        "host-launched wrapper wrote it")
            # 1) ask-sha pairing through the typed results.
            paired = []
            for record in typed_records:
                if record.get("seat") != seat_name or ask_sha is None:
                    continue
                if record.get("ask_sha256") != ask_sha:
                    continue
                named = [p for p in hits if p["name"] == record.get("packet")]
                if not named:
                    continue
                if _nonempty_str(record.get("packet_sha256")) \
                        and named[0]["sha256"] != record["packet_sha256"]:
                    continue  # pointer integrity: the record names other bytes
                paired.append(named[0])
            if paired:
                paired.sort(key=lambda p: (-_packet_mtime(p["path"]),
                                           p["name"]))
                packet = paired[0]
                ambiguity = ""
                if len(paired) > 1:
                    ambiguity = (" (%d typed records pair ask sha %s; picked "
                                 "newest by mtime: %s)"
                                 % (len(paired), ask_sha[:12], packet["name"]))
                note = ("zcode bridge: receipt packet %s landed for ask sha "
                        "%s (paired via the typed result, state %s, "
                        "evidence %s)%s; %s"
                        % (packet["name"], ask_sha[:12],
                           packet["record"]["state"],
                           _clip(packet["record"]["evidence"], 32),
                           ambiguity, boundary))
                return {"disposition": "executed", "model_seat": True,
                        "receipt": packet["path"], "note": note}
            # 2) freshness rule: nothing was proven ask-bound by a record.
            if ask_mtime is not None:
                fresh = [p for p in hits
                         if _packet_mtime(p["path"]) >= ask_mtime]
                stale = [p for p in hits
                         if _packet_mtime(p["path"]) < ask_mtime]
            else:
                fresh, stale = [], list(hits)
            if fresh:
                fresh.sort(key=lambda p: (-_packet_mtime(p["path"]),
                                          p["name"]))
                packet = fresh[0]
                note = ("zcode bridge: receipt packet %s landed (state %s, "
                        "evidence %s); no typed record pairs ask sha %s "
                        "(entry pin %s), %d packet(s) newer than the ask "
                        "file, picked newest by mtime%s; %s"
                        % (packet["name"], packet["record"]["state"],
                           _clip(packet["record"]["evidence"], 32),
                           ask_sha[:12] if ask_sha else "<unreadable>",
                           _clip(entry_sha, 12)
                           if _nonempty_str(entry_sha) else "<unset>",
                           len(fresh),
                           (" (ambiguity: %d fresh candidates)"
                            % len(fresh)) if len(fresh) > 1 else "",
                           boundary))
                return {"disposition": "executed", "model_seat": True,
                        "receipt": packet["path"], "note": note}
            # 3) stale-only or unprovable: never fake executed.
            if stale:
                why = ("%d packet(s) for seat %r predate the ask file "
                       "(stale: %s) and are not settled"
                       % (len(stale), seat_name,
                          ", ".join(sorted(p["name"] for p in stale)[:3])))
            else:
                why = ("the ask file is unreadable so no packet can be "
                       "proven to belong to this ask")
            bad = len(reds) + len(typed_reds)
            note = ("zcode bridge: no receipt packet for seat %r is "
                    "settleable yet (%s; %d malformed packet/result(s) "
                    "seen); settled skipped-honest -- the wrapper must be "
                    "host-launched first (registered, not hidden)"
                    % (seat_name, why, bad))
    return {"disposition": "skipped-honest", "model_seat": True,
            "receipt": None, "note": note}


# ----------------------------------------------------------------- journal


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
                    _fault("journal row %d field %s must be a non-empty "
                           "string: %s" % (lineno, key, path))
            if row["verdict"] not in VERDICTS:
                _fault("journal row %d verdict must be one of %s: %s"
                       % (lineno, str(VERDICTS), path))
            rows.append(row)
    return rows


def input_state_digest(context, packets, settled_shas):
    """sha256 over context bytes, the sorted packet inventory, and the
    settled ledger sha set as of pass start."""
    parts = [b"zcode-bridge-input\x00", canonical_bytes(context), b"\x00"]
    for packet in sorted(packets, key=lambda p: p["name"]):
        parts.append(("%s:%s\n" % (packet["name"], packet["sha256"]))
                     .encode("ascii"))
    for sha in sorted(settled_shas):
        parts.append((sha + "\n").encode("ascii"))
    return _sha256_hex(b"".join(parts))


def append_journal(journal_path, step_id, content_sha, result_ref, verdict,
                   reds):
    """Append one row under the replay and zero-re-row rules."""
    rows = _journal_rows(journal_path)
    for row in rows:
        if row["content_sha256"] == content_sha and row["verdict"] != verdict:
            reds.append(Red("PH-C9-REPLAY-DIVERGE", "journal",
                            "settled journal row for content_sha256 %s "
                            "carries verdict %r; fresh verdict %r diverges "
                            "(resume replays settled entries; nothing "
                            "appended)" % (content_sha[:12],
                                           row["verdict"], verdict)))
            return False
    new_row = {"step_id": step_id, "content_sha256": content_sha,
               "result_ref": result_ref, "verdict": verdict}
    if not any(row == new_row for row in rows):
        with open(journal_path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(new_row, ensure_ascii=True) + "\n")
    return True


# ----------------------------------------------------------------- CLI


def load_file(context_path):
    """CLI body of load: returns (rc, lines to print)."""
    try:
        with open(context_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("context unreadable: %s" % exc)
    try:
        context = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        red = Red("PH-C7-CONTEXT-JSONPARSE", "<context>",
                  "context bytes are not valid UTF-8 JSON: %s" % exc)
        return RC_RED, [red.line()]
    packets, reds = load(context)
    lines = [red.line() for red in reds]
    lines.append(json.dumps({"dispatch": packets}, ensure_ascii=True,
                            sort_keys=True))
    if not reds:
        lines.append("GREEN %s %s" % (FACE, os.path.basename(context_path)))
    return (RC_RED if reds else RC_GREEN), lines


def spawn_file(context_path, template_path=None):
    """CLI body of spawn: context -> packets -> wrapper; returns (rc, lines)."""
    try:
        with open(context_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("context unreadable: %s" % exc)
    try:
        context = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        red = Red("PH-C7-CONTEXT-JSONPARSE", "<context>",
                  "context bytes are not valid UTF-8 JSON: %s" % exc)
        return RC_RED, [red.line()]
    reds = validate_context(context)
    if reds:
        return RC_RED, [red.line() for red in reds]
    _dispatch, dispatch_reds = load(context)
    reds.extend(dispatch_reds)
    packets, packet_reds = context_to_packets(context)
    reds.extend(packet_reds)
    if reds:
        return RC_RED, [red.line() for red in reds]
    wrapper_path, summary, spawn_reds = spawn(
        packets, context["wave_id"], spool_dir=context.get("spool_dir"),
        template_path=template_path)
    reds.extend(spawn_reds)
    lines = [red.line() for red in reds]
    lines.append(json.dumps({"wrapper": wrapper_path,
                             "summary": summary}, ensure_ascii=True,
                            sort_keys=True))
    if not reds:
        lines.append("GREEN %s %s" % (FACE, os.path.basename(context_path)))
    return (RC_RED if reds else RC_GREEN), lines


def collect_once(context, journal_path=None, step_id=None):
    """One ingest pass; returns (rc, lines to print)."""
    reds_pre = validate_context(context)
    if reds_pre:
        return RC_RED, [red.line() for red in reds_pre]
    spool_dir = resolve_spool_dir(context)
    packets, _spool_reds = read_spool(spool_dir)
    settled_rows = read_ledger(spool_dir) if os.path.isdir(spool_dir) else []
    settled_shas = set(row["sha256"] for row in settled_rows)
    content_sha = input_state_digest(context, packets, settled_shas)
    receipts, summary, reds = collect(context)
    verdict = "red" if reds else "pass"
    if journal_path is not None:
        result_ref = "%s#ingested=%d/settled=%d" % (
            context["wave_id"], summary.get("new_ingested", 0),
            summary.get("settled_skipped", 0))
        append_journal(journal_path, step_id, content_sha, result_ref,
                       verdict, reds)
    lines = [red.line() for red in reds]
    lines.append(json.dumps(summarize(receipts, summary), ensure_ascii=True,
                            sort_keys=True))
    if verdict == "pass":
        lines.append("GREEN %s" % FACE)
    return (RC_RED if verdict == "red" else RC_GREEN), lines


def collect_file(context_path, journal_path=None, step_id=None):
    """CLI body of collect: returns (rc, lines to print)."""
    try:
        with open(context_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("context unreadable: %s" % exc)
    try:
        context = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        red = Red("PH-C7-CONTEXT-JSONPARSE", "<context>",
                  "context bytes are not valid UTF-8 JSON: %s" % exc)
        return RC_RED, [red.line()]
    rc, lines = collect_once(context, journal_path=journal_path,
                             step_id=step_id)
    for line in lines:
        print(line)
    return rc


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="seat-driver bridge carrier face (pure stdlib; renders "
                    "the host-launched wrapper from the template, ingests "
                    "receipt packets idempotently by content sha, relays "
                    "PRM feedback rows; never launches anything)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_load = sub.add_parser("load", help="load(context) -> dispatch packets")
    p_load.add_argument("context", help="context JSON file")
    p_load.set_defaults(func="load")
    p_spawn = sub.add_parser("spawn",
                             help="spawn(context) -> wrapper path (host "
                                  "launches it; the engine cannot "
                                  "self-launch)")
    p_spawn.add_argument("context", help="context JSON file")
    p_spawn.add_argument("--template", default=None,
                         help="wrapper template override (default: "
                              "engine/templates/wrapper-template.dwf.ts)")
    p_spawn.set_defaults(func="spawn")
    p_collect = sub.add_parser("collect", help="collect(context) -> receipts")
    p_collect.add_argument("context", help="context JSON file")
    p_collect.add_argument(
        "--journal", default=None,
        help="append-only carrier journal JSONL (rows: step_id, "
             "content_sha256, result_ref, verdict)")
    p_collect.add_argument(
        "--step-id", default=None,
        help="step identity carried on the journal row (required with "
             "--journal)")
    p_collect.set_defaults(func="collect")
    p_selftest = sub.add_parser(
        "selftest",
        help="run the selftest vectors; rc0 iff every vector passes")
    p_selftest.set_defaults(func="selftest")
    args = parser.parse_args(argv)
    if args.func == "load":
        rc, lines = load_file(args.context)
        for line in lines:
            print(line)
    elif args.func == "spawn":
        rc, lines = spawn_file(args.context, template_path=args.template)
        for line in lines:
            print(line)
    elif args.func == "collect":
        rc = collect_file(args.context, journal_path=args.journal,
                          step_id=args.step_id)
    else:
        rc = run_selftest()
    return rc


# ---------------------------------------------------------------- selftest


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _mini_context(seats=None, spool_dir=None, feedback_path=None):
    context = {
        "wave_id": "mini-wave",
        "wave_version": "1.0.0",
        "shared": None,
        "seats": [
            {"name": "intake", "kind": "model", "phase": "intake",
             "ask": None},
            {"name": "judge", "kind": "model", "phase": "intake",
             "ask": None},
        ],
    }
    if seats is not None:
        context["seats"] = seats
    if spool_dir is not None:
        context["spool_dir"] = spool_dir
    if feedback_path is not None:
        context["feedback_path"] = feedback_path
    return context


def _stage_ask(tmp, name, text="Read the shared document and summarize."):
    asks = os.path.join(tmp, "asks")
    os.makedirs(asks, exist_ok=True)
    path = os.path.join(asks, name + ".md")
    with open(path, "w", encoding="ascii") as handle:
        handle.write(text + "\n")
    return path


def _spawn_packets(context, tmp):
    packets = []
    for seat in context["seats"]:
        packets.append({"seat": seat["name"],
                        "ask_path": _stage_ask(tmp, seat["name"]),
                        "phase": seat.get("phase") or ""})
    return packets


def _packet_blob(seat, state, evidence):
    return canonical_bytes({"seat": seat, "state": state,
                            "evidence": evidence})


def run_selftest():
    """Run the selftest vectors; rc0 iff every vector passes."""
    results = []
    tmp = tempfile.mkdtemp(prefix="zcode_bridge_selftest_")
    try:
        template = default_template_path()
        if not os.path.isfile(template):
            _fault("wrapper template missing for selftest: %s" % template)
        spool = os.path.join(tmp, "spool", "mini-wave")

        # v01 load: one dispatch packet per seat, host-launch action, strict
        # shape; the dispatch names the honest boundary.
        context = _mini_context()
        packets, reds = load(context)
        ok = (not reds and len(packets) == 2
              and all(sorted(p.keys()) == sorted(DISPATCH_KEYS)
                      for p in packets)
              and all(p["action"] == "host-launch-wrapper" for p in packets)
              and all("cannot" in p["detail"] and "self-launch" in p["detail"]
                      for p in packets))
        results.append(_report(
            "v01", "load dispatches host-launch-wrapper and names the "
                   "honest boundary", ok,
            "2 packets, action=host-launch-wrapper, boundary in detail",
            [r.line() for r in reds]))

        # v02 spawn: renders the wrapper; placeholders filled; structural and
        # volatile screens green; file written at the expected path.
        packets = _spawn_packets(context, tmp)
        wrapper, summary, reds = spawn(packets, "mini-wave", spool_dir=spool,
                                       template_path=template)
        blob = b""
        if wrapper is not None and os.path.isfile(wrapper):
            with open(wrapper, "rb") as handle:
                blob = handle.read()
        ok = (not reds and wrapper is not None
              and summary["wrapper_written"] is True
              and wrapper.endswith("wrapper-mini-wave.dwf.ts")
              and b"@@WAVE_ID@@" not in blob
              and b"const WAVE_ID = 'mini-wave';" in blob
              and b'"intake"' in blob
              and b"@@SEAT_ARRAY@@" not in blob)
        results.append(_report(
            "v02", "spawn renders the wrapper with the wave id, spool and "
                   "seat array filled", ok,
            "wrapper written, zero @@ tokens, seats inlined as JSON",
            [r.line() for r in reds]))

        # v03 spawn is idempotent by content; conflicting bytes never
        # overwrite (PH-C9-WRAPPER-CONFLICT).
        wrapper2, summary2, reds2 = spawn(packets, "mini-wave",
                                          spool_dir=spool,
                                          template_path=template)
        ok = (not reds2 and wrapper2 == wrapper
              and summary2["wrapper_written"] is False
              and summary2["wrapper_preexisting"] is True)
        with open(wrapper, "rb") as handle:
            tampered = handle.read() + b"// stray edit\n"
        with open(wrapper, "wb") as handle:
            handle.write(tampered)
        _wrapper3, _summary3, reds3 = spawn(packets, "mini-wave",
                                            spool_dir=spool,
                                            template_path=template)
        conflict = any(r.code == "PH-C9-WRAPPER-CONFLICT" for r in reds3)
        with open(wrapper, "rb") as handle:
            after = handle.read()
        ok = (ok and conflict and after == tampered)
        results.append(_report(
            "v03", "re-render is a no-op; conflicting bytes red and never "
                   "overwritten", ok,
            "preexisting=True then PH-C9-WRAPPER-CONFLICT, file untouched",
            [r.line() for r in reds3]))
        os.remove(wrapper)

        # v04 volatile screen: an ask path carrying a date-like token reds
        # and nothing is written.
        dated = os.path.join(tmp, "asks-20991231")
        os.makedirs(dated, exist_ok=True)
        dated_ask = os.path.join(dated, "s.md")
        with open(dated_ask, "w", encoding="ascii") as handle:
            handle.write("ask\n")
        bad_packets = [{"seat": "intake", "ask_path": dated_ask,
                        "phase": "intake"}]
        _wrapper4, _summary4, reds4 = spawn(bad_packets, "mini-wave",
                                            spool_dir=spool,
                                            template_path=template)
        vol = any(r.code == "PH-C9-VOLATILE" for r in reds4)
        ok = vol and not os.path.exists(os.path.join(
            spool, "wrapper-mini-wave.dwf.ts"))
        results.append(_report(
            "v04", "volatile screen bites on a date-like ask path and no "
                   "wrapper is written", ok,
            "PH-C9-VOLATILE, zero wrapper bytes on disk",
            [r.line() for r in reds4]))

        # v05 structural screens: a template copy with an import line and a
        # Date.now bites; the clean template stays green.
        tampered_template = os.path.join(tmp, "tampered.dwf.ts")
        with open(template, "r", encoding="ascii") as handle:
            body = handle.read()
        with open(tampered_template, "w", encoding="ascii") as handle:
            handle.write("import fs from 'fs';\n" + body.replace(
                "const WAVE_ID", "const stamp = Date.now();\nconst WAVE_ID"))
        _wrapper5, _summary5, reds5 = spawn(packets, "mini-wave",
                                            spool_dir=spool,
                                            template_path=tampered_template)
        codes = set(r.code for r in reds5)
        ok = "PH-C7-STRUCT-LINE" in codes
        hits = " ".join(r.human for r in reds5 if r.code == "PH-C7-STRUCT-LINE")
        ok = ok and "import" in hits and "datenow" in hits
        results.append(_report(
            "v05", "structural screen bites on import and Date.now", ok,
            "PH-C7-STRUCT-LINE with import + datenow hits",
            [r.line() for r in reds5][:3]))

        # v06 collect: seeded packets settle by content sha; settled seats
        # and missing seats named; re-collect is a zero-re-row no-op.
        context6 = _mini_context(spool_dir=spool,
                                 feedback_path=os.path.join(tmp, "fb.jsonl"))
        os.makedirs(spool, exist_ok=True)
        for seat, state in (("intake", "PASS"), ("judge", "FAIL")):
            with open(os.path.join(
                    spool, "zcode-%s-%s.json"
                    % (seat, _sha256_hex(_packet_blob(
                        seat, state, "ran after host launch"))[:12])),
                    "wb") as handle:
                handle.write(_packet_blob(seat, state,
                                          "ran after host launch"))
        receipts6, summary6, reds6 = collect(context6)
        re_receipts, summary6b, reds6b = collect(context6)
        ok = (not reds6 and summary6["receipts"] == 2
              and summary6["new_ingested"] == 2
              and summary6["settled_seats"] == ["intake", "judge"]
              and summary6["missing_seats"] == []
              and not reds6b and summary6b["new_ingested"] == 0
              and summary6b["settled_skipped"] == 2
              and len(re_receipts) == 2)
        results.append(_report(
            "v06", "collect settles packets by content sha, names settled "
                   "and missing seats, re-collect adds nothing", ok,
            "ingested=2 then 0; settled_seats=[intake, judge]",
            [r.line() for r in reds6] + [r.line() for r in reds6b]))

        # v07 typed results: /2 rows (with ask_sha256) and legacy /1 rows
        # read under results/; a malformed one is red and never counted.
        resdir = os.path.join(spool, RESULTS_DIRNAME)
        os.makedirs(resdir, exist_ok=True)
        typed = dict(schema=TYPED_SCHEMA, seat="intake", wave_id="mini-wave",
                     state="PASS", evidence="ran", standards="loaded",
                     packet="zcode-intake-aa.json", packet_sha256="0" * 64,
                     ask_sha256="a" * 64)
        with open(os.path.join(resdir, "intake.receipt.json"), "wb") as handle:
            handle.write(canonical_bytes(typed))
        legacy = dict(schema=TYPED_SCHEMA_LEGACY, seat="judge",
                      wave_id="mini-wave", state="FAIL", evidence="ran",
                      standards="", packet="zcode-judge-bb.json",
                      packet_sha256="b" * 64)
        with open(os.path.join(resdir, "judge.receipt.json"), "wb") as handle:
            handle.write(canonical_bytes(legacy))
        with open(os.path.join(resdir, "broken.receipt.json"), "wb") as handle:
            handle.write(b"{\"schema\": \"x\"}")
        _receipts7, summary7, reds7 = collect(context6)
        codes7 = set(r.code for r in reds7)
        ok = (summary7["typed_results"] == 2
              and "PH-C7-TYPED-MISSINGKEY" in codes7)
        results.append(_report(
            "v07", "typed results read under results/ (schema /2 with "
                   "ask_sha256; legacy /1 stays valid); malformed named "
                   "and not counted", ok,
            "typed_results=2 plus one PH-C7-TYPED-MISSINGKEY",
            [r.line() for r in reds7][:3]))
        os.remove(os.path.join(resdir, "broken.receipt.json"))

        # v08 feedback relay: valid nine-field row lands in the engine
        # feedback volume; a re-relay keeps it (zero re-rows).
        row = dict(call_point="other", rubric_ver="R-PRM-1.3",
                   kind="worked", what="seat ask settled PASS",
                   evidence="summary line", suggestion="", seat="intake",
                   actor="zcode-bridge-wrapper", batch="mini-wave")
        fb_path = os.path.join(spool, FEEDBACK_SPOOL_NAME)
        with open(fb_path, "wb") as handle:
            handle.write(json.dumps(row, ensure_ascii=True,
                                    sort_keys=True).encode("ascii") + b"\n")
        _receipts8, summary8, reds8 = collect(context6)
        _receipts8b, summary8b, reds8b = collect(context6)
        sink = summary8["feedback_sink"]
        with open(sink, "r", encoding="utf-8") as handle:
            sink_rows = handle.readlines()
        ok = (not reds8 and summary8["feedback_appended"] == 1
              and len(sink_rows) == 1 and not reds8b
              and summary8b["feedback_appended"] == 0
              and summary8b["feedback_kept"] == 1)
        results.append(_report(
            "v08", "spool feedback rows relay to the engine volume once",
            ok, "appended=1 then kept=1, sink holds one row",
            [r.line() for r in reds8] + [r.line() for r in reds8b]))

        # v09 bad feedback rows: unknown kind and missing field are red by
        # line; a valid sibling row still relays.
        bad_row = dict(row)
        bad_row["kind"] = "maybe"
        with open(fb_path, "wb") as handle:
            handle.write(json.dumps(bad_row, ensure_ascii=True,
                                    sort_keys=True).encode("ascii") + b"\n")
            handle.write(json.dumps(row, ensure_ascii=True,
                                    sort_keys=True).encode("ascii") + b"\n")
        sink2 = os.path.join(tmp, "fb2.jsonl")
        context9 = _mini_context(spool_dir=spool, feedback_path=sink2)
        _receipts9, summary9, reds9 = collect(context9)
        ok = (summary9["feedback_appended"] == 1
              and any(r.code == "PH-C7-FEEDBACK-ROW"
                      and r.field.endswith(".kind") for r in reds9)
              and os.path.isfile(sink2))
        results.append(_report(
            "v09", "bad feedback row red by line; valid row still relays",
            ok, "one kind red + appended=1",
            [r.line() for r in reds9][:3]))
        with open(fb_path, "wb") as handle:
            handle.write(json.dumps(row, ensure_ascii=True,
                                    sort_keys=True).encode("ascii") + b"\n")

        # v10 wrapper presence: collect reports the wrapper when spawn ran,
        # wrapper_present False otherwise; run_seat honest on a miss and on
        # an unset spool (settlement determinism is v16/v17).
        ok = ("zcode-bridge" in CARRIER_NAMES
              and default_feedback_path("w").replace("\\", "/").endswith(
                  "journal/w.feedback.jsonl"))
        packets_v10 = [{"seat": "intake", "ask_path": _stage_ask(
            tmp, "intake", "ask for binding"), "phase": "intake"}]
        _wrapper10, _s10, reds10 = spawn(packets_v10, "mini-wave",
                                         spool_dir=spool,
                                         template_path=template)
        _receipts10, summary10, reds10b = collect(context6)
        asks10 = os.path.join(spool, "asks")
        os.makedirs(asks10, exist_ok=True)
        ask_path10 = os.path.join(asks10, "0-intake.md")
        with open(ask_path10, "w", encoding="ascii") as handle:
            handle.write("rendered ask\n")
        entry = {"seat.name": "intake", "phase.name": "intake",
                 "ask_path": ask_path10, "ask_sha256": "0" * 64}
        entry2 = dict(entry)
        entry2["seat.name"] = "ghost"
        disp_miss = run_seat(entry2)
        disp_none = run_seat({})
        ok = (ok and not reds10 and not reds10b
              and summary10["wrapper_present"] is True
              and disp_miss["disposition"] == "skipped-honest"
              and disp_miss["receipt"] is None
              and "host-launched" in disp_miss["note"]
              and disp_none["disposition"] == "skipped-honest"
              and disp_none["receipt"] is None)
        results.append(_report(
            "v10", "wrapper presence surfaced; run_seat honest on miss "
                   "and unset spool", ok,
            "wrapper_present=True; skipped-honest with the boundary in "
            "the note",
            [json.dumps(disp_miss, sort_keys=True)]
            + [r.line() for r in reds10]))

        # v11 explicit spool_dir missing is a FAULT (tool-side, rc2).
        bad_context = _mini_context(spool_dir=os.path.join(tmp, "nope"),
                                    feedback_path=os.path.join(tmp, "f3"))
        faulted = False
        try:
            collect(bad_context)
        except SystemExit as exc:
            faulted = exc.code == RC_FAULT
        results.append(_report(
            "v11", "explicit spool_dir that does not exist is a FAULT",
            faulted, "SystemExit rc=2", ["faulted=%s" % faulted]))

        # v12 template contract: four placeholders exactly once each; the
        # template bytes are ASCII and carry zero structural hits.
        with open(template, "r", encoding="ascii") as handle:
            tpl = handle.read()
        counts = {token: tpl.count(token) for token in PLACEHOLDERS}
        ok = (all(count == 1 for count in counts.values())
              and not _volatile_hits(tpl) and not _struct_hits(tpl)
              and os.path.abspath(template).replace("\\", "/").endswith(
                  "engine/templates/wrapper-template.dwf.ts"))
        results.append(_report(
            "v12", "template carries each placeholder once and passes both "
                   "screens", ok,
            "4 placeholders x1, zero volatile and structural hits",
            [json.dumps(counts, sort_keys=True)]
            + _volatile_hits(tpl) + _struct_hits(tpl)))

        # v13 JSONL law: every JSONL volume this face writes is LF-only
        # (newline="\n" on every append; no platform line-end translation).
        with open(ledger_path(spool), "rb") as handle:
            ledger_blob = handle.read()
        with open(os.path.join(tmp, "fb.jsonl"), "rb") as handle:
            sink_blob = handle.read()
        ok = (b"\r" not in ledger_blob and b"\r" not in sink_blob
              and ledger_blob.endswith(b"\n") and sink_blob.endswith(b"\n")
              and ledger_blob.count(b"\n") >= 2
              and sink_blob.count(b"\n") >= 1)
        results.append(_report(
            "v13", "driver ledger and feedback sink JSONL are LF-only", ok,
            "zero CR bytes, LF-terminated rows",
            ["ledger_bytes=%d cr=%d" % (len(ledger_blob),
                                        ledger_blob.count(b"\r")),
             "sink_bytes=%d cr=%d" % (len(sink_blob),
                                      sink_blob.count(b"\r"))]))

        # v14 red-line family discipline: a seat-name grammar fault is a
        # PH-E value fault (registry: PH-E is bad grammar / value faults;
        # rwf_spec.py _validate_seat uses PH-E-SEAT-NAME); only a genuinely
        # non-ASCII name is PH-D (the ASCII-filename discipline face).
        bad_ctx = _mini_context(seats=[{"name": "bad name"},
                                       {"name": "\u5ea7\u4f4d"}])
        reds14 = validate_context(bad_ctx)
        grammar14 = any(r.code == "PH-E-SEAT-NAME-GRAMMAR"
                        and r.field == "seats[0].name" for r in reds14)
        nonascii14 = any(r.code == "PH-D-SEAT-NAME-ASCII"
                         and r.field == "seats[1].name" for r in reds14)
        leak14 = any(r.code == "PH-D-SEAT-NAME-ASCII"
                     and r.field == "seats[0].name" for r in reds14)
        ask14 = _stage_ask(tmp, "intake")
        reds14b = validate_spawn_packets([{"seat": "bad name",
                                           "ask_path": ask14}])
        grammar14b = any(r.code == "PH-E-SEAT-NAME-GRAMMAR"
                         and r.field == "packets[0].seat" for r in reds14b)
        leak14b = any(r.code == "PH-D-SEAT-NAME-ASCII" for r in reds14b)
        ok = (grammar14 and nonascii14 and not leak14
              and grammar14b and not leak14b)
        results.append(_report(
            "v14", "seat grammar faults carry PH-E-SEAT-NAME-GRAMMAR; "
                   "PH-D-SEAT-NAME-ASCII stays non-ASCII-only", ok,
            "context and spawn packets: grammar named PH-E, non-ASCII "
            "named PH-D, zero family leaks",
            [r.line() for r in reds14] + [r.line() for r in reds14b]))

        # v15 carrier journal: one row per settled state; a byte-identical
        # row is never appended twice; the journal is LF-only JSONL.
        journal15 = os.path.join(tmp, "carrier-journal.jsonl")
        context15 = _mini_context(spool_dir=spool,
                                  feedback_path=os.path.join(
                                      tmp, "fb15.jsonl"))
        _rc15a, _lines15a = collect_once(context15, journal_path=journal15,
                                         step_id="s1")
        _rc15b, _lines15b = collect_once(context15, journal_path=journal15,
                                         step_id="s1")
        with open(journal15, "rb") as handle:
            journal_blob = handle.read()
        rows15 = [json.loads(line) for line
                  in journal_blob.decode("utf-8").splitlines() if line.strip()]
        ok = (len(rows15) == 1
              and rows15[0]["step_id"] == "s1"
              and rows15[0]["verdict"] in VERDICTS
              and re.match(r"^[0-9a-f]{64}$", rows15[0]["content_sha256"])
              and b"\r" not in journal_blob)
        results.append(_report(
            "v15", "carrier journal appends one row, zero re-rows, LF-only",
            ok, "exactly one s1 row, verdict in registry, no CR bytes",
            [json.dumps(rows15, sort_keys=True)[:400]]))

        # v16 run_seat settlement determinism: a packet older than the ask
        # file predates this ask and is never settled executed (the
        # hits[0]-by-content-sha bug this face shipped with); a packet
        # newer than the ask file lands executed with the pick named in
        # the note and the entry pin divergence disclosed.
        spool2 = os.path.join(tmp, "spool2", "mini-wave")
        asks2 = os.path.join(spool2, "asks")
        os.makedirs(asks2, exist_ok=True)
        ask2 = os.path.join(asks2, "0-intake.md")
        with open(ask2, "w", encoding="ascii", newline="\n") as handle:
            handle.write("rendered ask v16\n")
        t0, t1, t2 = 1000000000.0, 1100000000.0, 1200000000.0
        os.utime(ask2, (t1, t1))
        blob16 = _packet_blob("intake", "PASS", "stale run evidence")
        stale_name = "zcode-intake-%s.json" % _sha256_hex(blob16)[:12]
        stale_path = os.path.join(spool2, stale_name)
        with open(stale_path, "wb") as handle:
            handle.write(blob16)
        os.utime(stale_path, (t0, t0))
        entry16 = {"seat.name": "intake", "phase.name": "intake",
                   "ask_path": ask2, "ask_sha256": "0" * 64}
        disp_stale = run_seat(dict(entry16))
        blob16b = _packet_blob("intake", "PASS", "fresh run evidence")
        fresh_name = "zcode-intake-%s.json" % _sha256_hex(blob16b)[:12]
        fresh_path = os.path.join(spool2, fresh_name)
        with open(fresh_path, "wb") as handle:
            handle.write(blob16b)
        os.utime(fresh_path, (t2, t2))
        disp_fresh = run_seat(dict(entry16))
        ok = (disp_stale["disposition"] == "skipped-honest"
              and disp_stale["receipt"] is None
              and "stale" in disp_stale["note"]
              and stale_name in disp_stale["note"]
              and disp_fresh["disposition"] == "executed"
              and os.path.basename(disp_fresh["receipt"]) == fresh_name
              and "newest by mtime" in disp_fresh["note"]
              and "no typed record pairs" in disp_fresh["note"]
              and "entry pin 000000000000" in disp_fresh["note"])
        results.append(_report(
            "v16", "run_seat never settles a stale packet; a fresh packet "
                   "lands executed with the pick and pin divergence named",
            ok,
            "stale -> skipped-honest naming the stale packet; fresh -> "
            "executed newest-by-mtime with the entry pin disclosed",
            [json.dumps(disp_stale, sort_keys=True),
             json.dumps(disp_fresh, sort_keys=True)]))

        # v17 run_seat ask-sha pairing: the typed result (schema /2) binds
        # the landed packet to the ask bytes -- sha pairing overrides the
        # freshness filter (same-bytes re-runs keep their old packet
        # mtime); multi-pair and multi-fresh resolve newest-by-mtime with
        # the ambiguity named.
        typed_dir = os.path.join(spool2, RESULTS_DIRNAME)
        os.makedirs(typed_dir, exist_ok=True)
        # the pairing key is the sha of the ask file bytes AS ON DISK --
        # the same quantity the wrapper writer hashes at launch
        ask_sha17 = _ask_file_sha256(ask2)
        rec_a = dict(schema=TYPED_SCHEMA, seat="intake",
                     wave_id="mini-wave", state="PASS",
                     evidence="stale run evidence", standards="loaded",
                     packet=stale_name, packet_sha256=_sha256_hex(blob16),
                     ask_sha256=ask_sha17)
        with open(os.path.join(typed_dir, "intake.receipt.json"),
                  "wb") as handle:
            handle.write(canonical_bytes(rec_a))
        disp_pair = run_seat(dict(entry16))
        rec_b = dict(rec_a)
        rec_b["packet"] = fresh_name
        rec_b["packet_sha256"] = _sha256_hex(blob16b)
        with open(os.path.join(typed_dir, "intake-2.receipt.json"),
                  "wb") as handle:
            handle.write(canonical_bytes(rec_b))
        disp_multi = run_seat(dict(entry16))
        os.remove(os.path.join(typed_dir, "intake.receipt.json"))
        os.remove(os.path.join(typed_dir, "intake-2.receipt.json"))
        blob16c = _packet_blob("intake", "PASS", "second fresh evidence")
        fresh2_name = "zcode-intake-%s.json" % _sha256_hex(blob16c)[:12]
        fresh2_path = os.path.join(spool2, fresh2_name)
        with open(fresh2_path, "wb") as handle:
            handle.write(blob16c)
        os.utime(fresh2_path, (t2 + 5, t2 + 5))
        disp_multi2 = run_seat(dict(entry16))
        ok = (disp_pair["disposition"] == "executed"
              and os.path.basename(disp_pair["receipt"]) == stale_name
              and "paired via the typed result" in disp_pair["note"]
              and ask_sha17[:12] in disp_pair["note"]
              and disp_multi["disposition"] == "executed"
              and os.path.basename(disp_multi["receipt"]) == fresh_name
              and "2 typed records pair" in disp_multi["note"]
              and disp_multi2["disposition"] == "executed"
              and os.path.basename(disp_multi2["receipt"]) == fresh2_name
              and "(ambiguity: 2 fresh candidates)" in disp_multi2["note"])
        results.append(_report(
            "v17", "typed-result ask-sha pairing binds the packet; multi "
                   "hits resolve newest-by-mtime with the ambiguity named",
            ok,
            "paired -> executed naming the ask sha (staleness overridden "
            "by proof); 2 records pair -> newest packet; no records -> "
            "2 fresh candidates named",
            [json.dumps(disp_pair, sort_keys=True),
             json.dumps(disp_multi, sort_keys=True),
             json.dumps(disp_multi2, sort_keys=True)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


if __name__ == "__main__":
    sys.exit(main())
