#!/usr/bin/env python3
# -*- coding: ascii -*-
"""rwf-plugins/1 plugin registry and stage loader (engine face: registry).

This face is THE openness contract of the engine: any tool, face, or plain
function can be embedded into a wave run by registering it here, with zero
engine change.  The wave spec face (engine/rwf_spec.py) checks plugin entry
FORM only; this face is the load-time surface it points at: every slot
"resolves registered-plugin-first with built-in fallback at engine load"
(rwf_spec.py, module docstring, plugins section) and face names are "bound
through the engine plugin registry at load" (rwf_spec.py, plugins contract).

Registry contract (rwf-plugins/1)
---------------------------------
The registry file is ``registry.json`` next to this script.  One JSON object
with EXACTLY the following keys (strict shape; unknown keys are red):

    {
      "kind":  "rwf-plugins/1",
      "slots": {
        "before_intake":       [entry...],
        "after_route":         [entry...],
        "ask_transform":       [entry...],
        "receipt_adjudicator": [entry...],
        "feedback_sink":       [entry...]
      }
    }

The five slot names are the PLUGIN_SLOTS of engine/rwf_spec.py (the spec
face shares this exact tuple; selftest vector v15 asserts the equality).
Slot lists are ordered: plugins run in list order, first listed first run.

An entry is either
  (a) a face name: ^[a-z][a-z0-9_-]*$ (same grammar as the spec face,
      rwf_spec.py FACE_NAME_RE), bound in this process through
      ``register_face(name, func)``; or
  (b) an existing script path: a string containing "/" or "\\" or ending
      in ".py" (same path-likeness test as the spec face).  Absolute paths
      are used as-is; relative paths resolve against the registry file's
      directory.  A path-like entry that does not exist on disk is red.
  Engine discipline: a script path must be ASCII end to end.

Script plugin protocol
----------------------
A script plugin is one Python file loaded in-process (importlib; this face
spawns no subprocess -- subprocess belongs to the gate execution site).
The module must expose ``run(context)`` returning a JSON-able dict (the
new stage context).  Anything else -- module-level exception, missing or
non-callable ``run``, non-dict return -- is a loud red naming the plugin
and the slot.

Built-in fallback
-----------------
A slot with no registered entries falls back to that stage's built-in
behavior: an identity no-op recorded in the stage trace as source=builtin
so a caller can always tell "a plugin ran" from "the built-in ran".  The
built-in carries no judgment of its own: for receipt_adjudicator the trace
verdict stays "unadjudicated" rather than inventing an acceptance.

Pathology registry (family prefixes; style mirrors engine/rwf_spec.py)
----------------------------------------------------------------------
    PL-C7-*  misplaced or unknown shape: bad registry kind, missing or
             unknown slot key, entry that is neither a face name nor an
             existing script path, script without a callable run().
    PL-C9-*  volatile or derived content that diverges on replay: a fresh
             stage verdict that diverges from the settled journal verdict.
    PL-E-*   value faults (non-string entry).
    PL-D-*   engine discipline faults (non-ASCII script path).
    PL-R-*   runtime plugin faults: the plugin raised or returned a
             non-dict.  Fail-loud by contract: the stage stops at the
             first failing plugin and the red line names plugin + slot.

Red line format (two-form signature, identical to the spec face)
----------------------------------------------------------------
    RED <code> field=<dotted-path> :: <human form>
Every red found is printed; none is suppressed (full listing, no half
report).  Tool-side faults (unreadable registry, unreadable journal, bad
usage) print "FAULT ..." on stderr and exit 2; they never masquerade as
artifact reds.

Journal contract (append-only; mirrors the spec face)
-----------------------------------------------------
With --journal PATH --step-id ID, one JSONL row is appended per
validate/run:

    {"step_id": ..., "registry_sha256": <input digest hex>,
     "result_ref": "<registry basename>#GREEN|#REDS=<n>",
     "verdict": "pass" | "red"}

The run digest covers the registry bytes, the slot, and the canonical
context JSON, so a settled row pins the exact inputs.  Rows are only ever
appended.  Replay: if a settled row already carries the same digest, the
fresh verdict must equal the settled verdict; a mismatch is red
PL-C9-REPLAY-DIVERGE and nothing is appended (resume = replay of settled
entries).  Idempotency: a byte-identical row is not appended twice.

Exit codes
----------
    0  green (registry green / stage ran / selftest all pass)
    1  red (all red lines printed)
    2  tool-side fault ("FAULT ..." on stderr)
"""

import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
from contextlib import redirect_stdout

FACE = "registry"
REGISTRY_KIND = "rwf-plugins/1"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

# Shared with engine/rwf_spec.py PLUGIN_SLOTS (spec face rwf_spec.py:198-199).
PLUGIN_SLOTS = ("before_intake", "after_route", "ask_transform",
                "receipt_adjudicator", "feedback_sink")

ROOT_KEYS = ("kind", "slots")
FACE_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
JOURNAL_KEYS = ("step_id", "registry_sha256", "result_ref", "verdict")
VERDICTS = ("pass", "red")

SCRIPT_HINT = ("a string containing \"/\" or \"\\\" or ending in \".py\"")


class Red(object):
    """One failed check: machine form (code + field) plus human form."""

    __slots__ = ("code", "field", "human")

    def __init__(self, code, field, human):
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "RED %s field=%s :: %s" % (self.code, self.field, self.human)


class RegistryRedError(Exception):
    """Raised when an operation hits red lines; carries the Red objects."""

    def __init__(self, reds):
        Exception.__init__(self, "\n".join(r.line() for r in reds))
        self.reds = reds


class PluginStageError(RegistryRedError):
    """A plugin failed at run time; the red names the plugin and the slot."""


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


def _nonempty_str(value):
    return _is_str(value) and value != ""


def _strict_keys(reds, obj, required, optional, prefix, field):
    """Strict shape: missing required keys and unknown keys are both red."""
    for key in required:
        if key not in obj:
            _add(reds, prefix + "-MISSINGKEY", "%s.%s" % (field, key),
                 "required key is missing")
    for key in obj:
        if key not in required and key not in optional:
            _add(reds, prefix + "-UNKNOWNKEY", "%s.%s" % (field, key),
                 "unknown key under %s (strict shape: the contract fixes the "
                 "key set)" % field)


def _is_ascii(text):
    return all(ord(ch) < 128 for ch in text)


def _looks_like_path(entry):
    """Same path-likeness test as the spec face (rwf_spec.py)."""
    return ("/" in entry) or ("\\" in entry) or entry.endswith(".py")


def default_registry_path():
    """registry.json ships next to this script."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "registry.json")


# ---------------------------------------------------------------------------
# Face table: in-process bindings for face-name entries.
# ---------------------------------------------------------------------------

_FACES = {}


def register_face(name, func, replace=False):
    """Bind a face name to a callable in this process (openness API).

    Face names follow the spec-face grammar ^[a-z][a-z0-9_-]*$.  Registering
    an already-bound name without replace=True is a loud fault: silent
    rebinding would let one registry edit hijack another face's behavior.
    """
    if not isinstance(name, str) or not FACE_NAME_RE.match(name or ""):
        raise ValueError(
            "FAULT face name %r violates the grammar ^%s$"
            % (name, FACE_NAME_RE.pattern))
    if not callable(func):
        raise ValueError("FAULT face %r must bind a callable" % name)
    if name in _FACES and not replace:
        raise ValueError(
            "FAULT face %r is already bound; pass replace=True to rebind "
            "deliberately" % name)
    _FACES[name] = func
    return name


def unregister_face(name):
    """Drop one face binding; returns True when a binding was removed."""
    return _FACES.pop(name, None) is not None


def bound_faces():
    """Sorted snapshot of currently bound face names (diagnostics)."""
    return sorted(_FACES)


# ---------------------------------------------------------------------------
# Registry validation.
# ---------------------------------------------------------------------------

def _validate_entry(entry, slot, index, base_dir, reds):
    field = "slots.%s[%d]" % (slot, index)
    if not _needs(reds, _is_str(entry), "PL-E-ENTRYTYPE", field,
                  "plugin entry must be a string"):
        return
    if entry == "":
        _add(reds, "PL-C7-PLUGIN-ENTRY", field,
             "plugin entry is empty; give a face name or an existing "
             "script path")
    elif _looks_like_path(entry):
        if not _needs(reds, _is_ascii(entry), "PL-D-ENTRY-ASCII", field,
                      "plugin script path must be ASCII end to end "
                      "(engine discipline: ASCII filenames), got %r"
                      % _clip(entry)):
            return
        if os.path.isabs(entry):
            path = entry
        else:
            path = os.path.join(base_dir, entry)
        if not os.path.isfile(path):
            _add(reds, "PL-C7-PLUGIN-ENTRY", field,
                 "plugin entry is a path-like script that does not exist: "
                 "%s (resolved %s)" % (entry, path))
    elif not FACE_NAME_RE.match(entry):
        _add(reds, "PL-C7-PLUGIN-ENTRY", field,
             "plugin entry %r is neither a face name (^%s) nor an existing "
             "script path (%s)" % (_clip(entry), FACE_NAME_RE.pattern,
                                   SCRIPT_HINT))


def validate_registry(root, base_dir=None):
    """Validate one decoded registry object; return the red list."""
    reds = []
    if not _needs(reds, isinstance(root, dict), "PL-C7-ROOT-NOTOBJ", "<root>",
                  "registry root must be a JSON object"):
        return reds
    _strict_keys(reds, root, ROOT_KEYS, (), "PL-C7-ROOT", "<root>")
    kind = root.get("kind")
    if _needs(reds, _nonempty_str(kind), "PL-C7-KIND", "kind",
              "registry kind must be a non-empty string"):
        if kind != REGISTRY_KIND:
            _add(reds, "PL-C7-KIND", "kind",
                 "registry kind must be %r, got %r" % (REGISTRY_KIND,
                                                       _clip(kind)))
    slots = root.get("slots")
    if not _needs(reds, isinstance(slots, dict), "PL-C7-SLOTS-NOTOBJ",
                  "slots", "slots must be a JSON object"):
        return reds
    _strict_keys(reds, slots, PLUGIN_SLOTS, (), "PL-C7-SLOTS", "slots")
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(default_registry_path()))
    for slot in PLUGIN_SLOTS:
        entries = slots.get(slot)
        if not isinstance(entries, list):
            continue  # missing/non-list slot already red by _strict_keys
        for i, entry in enumerate(entries):
            _validate_entry(entry, slot, i, base_dir, reds)
    return reds


def load_registry(path=None):
    """Load and validate the registry file.

    Returns (root, registry_bytes).  Raises RegistryRedError on red lines
    (the artifact is the thing that failed -- never a silent fallback).
    """
    path = path or default_registry_path()
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("registry unreadable: %s" % exc)
    try:
        root = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise RegistryRedError([
            Red("PL-C7-JSONPARSE", "<root>",
                "registry bytes are not valid UTF-8 JSON: %s" % exc)])
    base_dir = os.path.dirname(os.path.abspath(path))
    reds = validate_registry(root, base_dir=base_dir)
    if reds:
        raise RegistryRedError(reds)
    return root, raw


# ---------------------------------------------------------------------------
# Built-in fallback behaviors (one per stage; documented in README.md).
# All builtins are honest no-ops: they never fabricate a judgment or a
# transform; the stage trace records source=builtin so a caller can always
# tell "a plugin ran" from "the built-in ran".
# ---------------------------------------------------------------------------

def _builtin_passthrough(context, _detail):
    return dict(context)


def _builtin_run(slot):
    detail = {
        "before_intake": "no intake pre-pass registered; context passes through untouched",
        "after_route": "no route post-pass registered; context passes through untouched",
        "ask_transform": "no ask transform registered; ask text stays as issued",
        "receipt_adjudicator": "no adjudicator registered; trace verdict stays unadjudicated",
        "feedback_sink": "no sink registered; feedback is not written anywhere",
    }[slot]
    return lambda context: _builtin_passthrough(context, detail), detail


# ---------------------------------------------------------------------------
# Plugin resolution and stage execution.
# ---------------------------------------------------------------------------

def _load_script(path, field, entry):
    """Import one script plugin; return its run() callable or raise reds."""
    stem = os.path.splitext(os.path.basename(path))[0]
    module_name = "cwplug_" + re.sub(r"[^A-Za-z0-9_]", "_", stem)
    try:
        spec = importlib.util.spec_from_file_location(module_name, path)
    except (ValueError, OSError) as exc:
        raise PluginStageError([
            Red("PL-R-PLUGIN-FAIL", field,
                "plugin script %r cannot be imported: %s"
                % (_clip(entry), _clip(exc)))])
    if spec is None or spec.loader is None:
        raise PluginStageError([
            Red("PL-R-PLUGIN-FAIL", field,
                "plugin script %r has no importable loader" % _clip(entry))])
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module  # bound for the call; caller pops it
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise PluginStageError([
            Red("PL-R-PLUGIN-FAIL", field,
                "plugin %r failed at import: %s" % (_clip(entry),
                                                    _clip(exc)))])
    run = getattr(module, "run", None)
    if not callable(run):
        raise PluginStageError([
            Red("PL-C7-PLUGIN-ENTRY", field,
                "script plugin %r exposes no callable run(context); the "
                "script protocol is run(context) -> dict" % _clip(entry))])
    return module_name, run


def _drop_script_module(module_name):
    sys.modules.pop(module_name, None)


def _call_plugin(entry, field, run, context):
    """Invoke one plugin; dict-in dict-out or loud red naming plugin+slot."""
    try:
        result = run(context)
    except PluginStageError:
        raise
    except Exception as exc:
        raise PluginStageError([
            Red("PL-R-PLUGIN-FAIL", field,
                "plugin %r failed: %s" % (_clip(entry), _clip(exc)))])
    if not isinstance(result, dict):
        raise PluginStageError([
            Red("PL-R-PLUGIN-RETURN", field,
                "plugin %r returned %s; the plugin protocol is "
                "run(context) -> dict"
                % (_clip(entry), type(result).__name__))])
    return result


class StageResult(object):
    """Ordered outcome of one stage run."""

    __slots__ = ("slot", "context", "trace", "builtin")

    def __init__(self, slot, context, trace, builtin):
        self.slot = slot
        self.context = context
        self.trace = trace
        self.builtin = builtin


def run_stage(slot, context=None, registry_path=None):
    """Run one stage: registered plugins in order, else the built-in.

    Returns a StageResult.  Raises RegistryRedError when the registry file
    itself is red, PluginStageError when a registered plugin fails (the
    red names the plugin and the slot).  Empty slot = built-in fallback.
    """
    if slot not in PLUGIN_SLOTS:
        _fault("unknown slot %r; the contract fixes the five slots %s"
               % (slot, ", ".join(PLUGIN_SLOTS)))
    if context is None:
        context = {}
    if not isinstance(context, dict):
        _fault("context must be a JSON object (dict), got %s"
               % type(context).__name__)
    root, _raw = load_registry(registry_path)
    reg_dir = os.path.dirname(os.path.abspath(
        registry_path or default_registry_path()))
    entries = root["slots"].get(slot) or []
    if not entries:
        run, detail = _builtin_run(slot)
        new_context = run(context)
        trace = [{"index": 0, "entry": "builtin", "source": "builtin",
                  "changed": new_context != context, "detail": detail}]
        return StageResult(slot, new_context, trace, True)
    trace = []
    current = dict(context)
    for i, entry in enumerate(entries):
        field = "slots.%s[%d]" % (slot, i)
        module_name = None
        if _looks_like_path(entry):
            path = entry if os.path.isabs(entry) else os.path.join(
                reg_dir, entry)
            module_name, run = _load_script(path, field, entry)
            source = "script"
        else:
            run = _FACES.get(entry)
            if run is None:
                raise PluginStageError([
                    Red("PL-C7-FACE-UNBOUND", field,
                        "face name %r is not bound in this process; bind it "
                        "via register_face(%r, func) or use a script path "
                        "entry" % (entry, entry))])
            source = "face"
        try:
            new_context = _call_plugin(entry, field, run, current)
        finally:
            if module_name is not None:
                _drop_script_module(module_name)
        trace.append({"index": i, "entry": entry, "source": source,
                      "changed": new_context != current,
                      "detail": "plugin returned the stage context"})
        current = new_context
    return StageResult(slot, current, trace, False)


# ---------------------------------------------------------------------------
# Journal (append-only; same replay discipline as the spec face).
# ---------------------------------------------------------------------------

def _fault(message):
    sys.stderr.write("FAULT %s\n" % message)
    sys.exit(RC_FAULT)


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def stage_input_digest(registry_bytes, slot, context):
    """Digest pinning the exact stage inputs (registry + slot + context)."""
    payload = b"rwf-plugins/1\x00" + registry_bytes + b"\x00slot=" \
        + slot.encode("ascii") + b"\x00context=" \
        + json.dumps(context, sort_keys=True, ensure_ascii=True).encode(
            "utf-8")
    return _sha256_hex(payload)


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


def journal_append(path, row, digest, verdict):
    """Replay-check then append one row; returns (red_or_None, appended).

    Replay: a settled row with the same digest must carry the same verdict,
    else PL-C9-REPLAY-DIVERGE and nothing is appended.  Idempotency: a
    byte-identical row is not appended twice.
    """
    rows = _journal_rows(path)
    for settled in rows:
        if settled["registry_sha256"] == digest and settled["verdict"] != verdict:
            return Red("PL-C9-REPLAY-DIVERGE", "journal",
                       "settled journal row for sha256 %s carries verdict %r; "
                       "fresh verdict %r diverges (resume replays settled "
                       "entries; nothing appended)"
                       % (digest[:12], settled["verdict"], verdict)), False
    if not any(settled == row for settled in rows):
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")
        return None, True
    return None, False


# ---------------------------------------------------------------------------
# CLI.
# ---------------------------------------------------------------------------

def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _cmd_validate(args):
    path = args.registry or default_registry_path()
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        _fault("registry unreadable: %s" % exc)
    digest = _sha256_hex(raw)
    try:
        root = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        reds = [Red("PL-C7-JSONPARSE", "<root>",
                    "registry bytes are not valid UTF-8 JSON: %s" % exc)]
    else:
        base_dir = os.path.dirname(os.path.abspath(path))
        reds = validate_registry(root, base_dir=base_dir)
    verdict = "red" if reds else "pass"
    if args.journal:
        if not args.step_id:
            _fault("--journal requires --step-id (journal rows carry "
                   "step_id by contract)")
        row = {"step_id": args.step_id, "registry_sha256": digest,
               "result_ref": "%s#%s" % (os.path.basename(path),
                                        "GREEN" if verdict == "pass"
                                        else "REDS=%d" % len(reds)),
               "verdict": verdict}
        diverge, _appended = journal_append(args.journal, row, digest, verdict)
        if diverge is not None:
            reds.append(diverge)
            verdict = "red"
    for red in reds:
        print(red.line())
    if verdict == "pass":
        print("GREEN %s %s" % (REGISTRY_KIND, os.path.basename(path)))
    return RC_RED if reds else RC_GREEN


def _cmd_run(args):
    context = {}
    if args.context:
        try:
            with open(args.context, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            _fault("context file unreadable: %s" % exc)
        try:
            context = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            _fault("context file is not valid UTF-8 JSON: %s" % exc)
        if not isinstance(context, dict):
            _fault("context file must hold a JSON object")
    path = args.registry or default_registry_path()
    try:
        result = run_stage(args.slot, context=context, registry_path=path)
    except RegistryRedError as exc:
        for red in exc.reds:
            print(red.line())
        print("RED stage %s" % args.slot)
        if args.journal:
            _journalize_run(args, path, args.slot, context, "red",
                            len(exc.reds))
        return RC_RED
    print("STAGE %s registry=%s plugins=%d builtin=%s"
          % (args.slot, os.path.basename(path), len(result.trace),
             "true" if result.builtin else "false"))
    for item in result.trace:
        print("TRACE %s[%d] %s source=%s changed=%s detail=%s"
              % (args.slot, item["index"], item["entry"], item["source"],
                 "true" if item["changed"] else "false",
                 _clip(item["detail"], 80)))
    print("GREEN stage %s" % args.slot)
    if args.journal:
        _journalize_run(args, path, args.slot, context, "pass", 0)
    return RC_GREEN


def _journalize_run(args, path, slot, context, verdict, reds_n):
    if not args.step_id:
        _fault("--journal requires --step-id (journal rows carry step_id "
               "by contract)")
    with open(path, "rb") as handle:
        raw = handle.read()
    digest = stage_input_digest(raw, slot, context)
    row = {"step_id": args.step_id, "registry_sha256": digest,
           "result_ref": "%s#%s" % (os.path.basename(path),
                                    "GREEN" if verdict == "pass"
                                    else "REDS=%d" % reds_n),
           "verdict": verdict}
    diverge, _appended = journal_append(args.journal, row, digest, verdict)
    if diverge is not None:
        print(diverge.line())
        sys.exit(RC_RED)


# ---------------------------------------------------------------------------
# Selftest vectors.
# ---------------------------------------------------------------------------

def _default_registry_obj():
    return {"kind": REGISTRY_KIND,
            "slots": {slot: [] for slot in PLUGIN_SLOTS}}


def _write_json(path, obj):
    data = json.dumps(obj, ensure_ascii=True, sort_keys=True).encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    return data


def _vector_shipped_green():
    """v01: the shipped default (five empty slots) validates green."""
    reds = validate_registry(_default_registry_obj())
    return _report("v01", "shipped default registry shape", not reds,
                   "zero reds", [r.line() for r in reds])


def _vector_slots_keys():
    """v02/v03: unknown and missing slot keys are both red (strict shape)."""
    obj = _default_registry_obj()
    obj["slots"]["extra_slot"] = []
    reds = validate_registry(obj)
    ok1 = _report("v02", "unknown slot key red", any(
        r.code == "PL-C7-SLOTS-UNKNOWNKEY" and r.field == "slots.extra_slot"
        for r in reds), "RED PL-C7-SLOTS-UNKNOWNKEY field=slots.extra_slot",
        [r.line() for r in reds])
    obj = _default_registry_obj()
    del obj["slots"]["feedback_sink"]
    reds = validate_registry(obj)
    ok2 = _report("v03", "missing slot key red", any(
        r.code == "PL-C7-SLOTS-MISSINGKEY" and r.field == "slots.feedback_sink"
        for r in reds), "RED PL-C7-SLOTS-MISSINGKEY "
        "field=slots.feedback_sink", [r.line() for r in reds])
    return ok1 and ok2


def _vector_kind():
    """v04: wrong registry kind is red."""
    obj = _default_registry_obj()
    obj["kind"] = "rwf-plugins/2"
    reds = validate_registry(obj)
    return _report("v04", "wrong registry kind red", any(
        r.code == "PL-C7-KIND" and r.field == "kind" for r in reds),
        "RED PL-C7-KIND field=kind", [r.line() for r in reds])


def _vector_entry_forms():
    """v05/v06/v07: entry form faults (bad face name, ghost path, non-ASCII)."""
    obj = _default_registry_obj()
    obj["slots"]["after_route"] = ["RouteLogger"]
    reds = validate_registry(obj)
    ok1 = _report("v05", "uppercase face name red", any(
        r.code == "PL-C7-PLUGIN-ENTRY" and r.field == "slots.after_route[0]"
        for r in reds), "RED PL-C7-PLUGIN-ENTRY field=slots.after_route[0]",
        [r.line() for r in reds])
    tmp = tempfile.mkdtemp(prefix="registry_selftest_")
    try:
        obj = _default_registry_obj()
        obj["slots"]["after_route"] = [os.path.join(tmp, "ghost.py")]
        reds = validate_registry(obj, base_dir=tmp)
        ok2 = _report("v06", "path-like entry missing on disk red", any(
            r.code == "PL-C7-PLUGIN-ENTRY"
            and r.field == "slots.after_route[0]" for r in reds),
            "RED PL-C7-PLUGIN-ENTRY field=slots.after_route[0]",
            [r.line() for r in reds])
        obj = _default_registry_obj()
        obj["slots"]["after_route"] = ["\u6458\u8981.py"]
        reds = validate_registry(obj, base_dir=tmp)
        ok3 = _report("v07", "non-ASCII script path red", any(
            r.code == "PL-D-ENTRY-ASCII"
            and r.field == "slots.after_route[0]" for r in reds),
            "RED PL-D-ENTRY-ASCII field=slots.after_route[0]",
            [r.line() for r in reds])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ok1 and ok2 and ok3


def _vector_order_and_fail(tmp):
    """v08 order proof + v09 fail-loud proof + v10/v11 script protocol."""
    ok = True
    marker_calls = []

    def make_marker(tag):
        def run(context):
            marker_calls.append(tag)
            context["markers"] = list(context.get("markers", [])) + [tag]
            return context
        return run

    register_face("plug-alpha", make_marker("alpha"))
    register_face("plug-beta", make_marker("beta"))
    try:
        obj = _default_registry_obj()
        obj["slots"]["after_route"] = ["plug-alpha", "plug-beta"]
        registry_path = os.path.join(tmp, "order-registry.json")
        _write_json(registry_path, obj)
        result = run_stage("after_route", context={"seed": 1},
                           registry_path=registry_path)
        trace_entries = [item["entry"] for item in result.trace]
        ok1 = _report(
            "v08", "plugins run in registry list order",
            trace_entries == ["plug-alpha", "plug-beta"]
            and result.context.get("markers") == ["alpha", "beta"]
            and all(item["source"] == "face" for item in result.trace)
            and not result.builtin,
            "trace and context markers in list order, source=face",
            ["trace=%r markers=%r" % (trace_entries,
                                      result.context.get("markers"))])

        def failing(context):
            raise RuntimeError("boom: injected failure")

        register_face("plug-boom", failing)
        try:
            obj = _default_registry_obj()
            obj["slots"]["receipt_adjudicator"] = ["plug-boom"]
            registry_path2 = os.path.join(tmp, "boom-registry.json")
            _write_json(registry_path2, obj)
            run_stage("receipt_adjudicator", context={},
                      registry_path=registry_path2)
            ok2 = _report("v09", "failing plugin must raise", False,
                          "PluginStageError", ["no error raised"])
        except PluginStageError as exc:
            lines = [r.line() for r in exc.reds]
            ok2 = _report(
                "v09", "failing plugin raises loud red naming plugin+slot",
                any(r.code == "PL-R-PLUGIN-FAIL"
                    and "plug-boom" in r.human
                    and r.field == "slots.receipt_adjudicator[0]"
                    for r in exc.reds),
                "RED PL-R-PLUGIN-FAIL field=slots.receipt_adjudicator[0] "
                "naming plug-boom", lines)

        script_ok = os.path.join(tmp, "plug_add_key.py")
        with open(script_ok, "w", encoding="ascii") as handle:
            handle.write(
                "# noop-with-effect script plugin (selftest fixture)\n"
                "def run(context):\n"
                "    out = dict(context)\n"
                "    out['script_ran'] = True\n"
                "    return out\n")
        obj = _default_registry_obj()
        obj["slots"]["before_intake"] = [script_ok]
        registry_path3 = os.path.join(tmp, "script-registry.json")
        _write_json(registry_path3, obj)
        result = run_stage("before_intake", context={"seed": 2},
                           registry_path=registry_path3)
        ok3 = _report(
            "v10", "script-path plugin loads and runs (dict in, dict out)",
            result.context.get("script_ran") is True
            and result.trace[0]["source"] == "script"
            and result.trace[0]["changed"] is True,
            "script_ran true, source=script, changed=true",
            ["context=%r trace0=%r" % (result.context, result.trace[0])])

        script_bare = os.path.join(tmp, "plug_bare.py")
        with open(script_bare, "w", encoding="ascii") as handle:
            handle.write("# script with no run() entry (selftest fixture)\n")
        obj = _default_registry_obj()
        obj["slots"]["before_intake"] = [script_bare]
        registry_path4 = os.path.join(tmp, "bare-registry.json")
        _write_json(registry_path4, obj)
        try:
            run_stage("before_intake", context={}, registry_path=registry_path4)
            ok4 = _report("v11", "script without run() must raise", False,
                          "PluginStageError", ["no error raised"])
        except PluginStageError as exc:
            ok4 = _report(
                "v11", "script without run() raises loud red",
                any(r.code == "PL-C7-PLUGIN-ENTRY"
                    and r.field == "slots.before_intake[0]" for r in exc.reds),
                "RED PL-C7-PLUGIN-ENTRY field=slots.before_intake[0]",
                [r.line() for r in exc.reds])
        ok = ok1 and ok2 and ok3 and ok4
    finally:
        unregister_face("plug-alpha")
        unregister_face("plug-beta")
        unregister_face("plug-boom")
    return ok


def _vector_builtin_fallback(tmp):
    """v12: empty slot falls back to the built-in, trace says so."""
    registry_path = os.path.join(tmp, "empty-registry.json")
    _write_json(registry_path, _default_registry_obj())
    result = run_stage("ask_transform", context={"ask": "keep me"},
                       registry_path=registry_path)
    item = result.trace[0]
    ok1 = _report(
        "v12", "empty slot falls back to the built-in identity",
        result.builtin is True and item["source"] == "builtin"
        and result.context == {"ask": "keep me"}
        and item["detail"] == "no ask transform registered; ask text stays "
                              "as issued",
        "builtin=true, context unchanged, honest detail",
        ["builtin=%r context=%r" % (result.builtin, result.context)])
    adjudged = run_stage("receipt_adjudicator", context={},
                         registry_path=registry_path)
    ok2 = _report(
        "v12b", "builtin adjudicator never fabricates a verdict",
        adjudged.builtin is True and adjudged.context == {}
        and "unadjudicated" in adjudged.trace[0]["detail"],
        "trace detail names unadjudicated, no verdict invented",
        [adjudged.trace[0]["detail"]])
    return ok1 and ok2


def _run_one(args_obj):
    """Drive _cmd_run with a tiny argv namespace (selftest helper)."""
    return _cmd_run(args_obj)


class _Args(object):
    def __init__(self, **kw):
        self.registry = None
        self.context = None
        self.journal = None
        self.step_id = None
        self.slot = "after_route"
        for key, value in kw.items():
            setattr(self, key, value)


def _vector_journal(tmp):
    """v13: a byte-identical green rerun appends exactly one row."""
    context_path = os.path.join(tmp, "ctx.json")
    _write_json(context_path, {"k": 1})
    registry_path = os.path.join(tmp, "jr-registry.json")
    _write_json(registry_path, _default_registry_obj())
    journal_path = os.path.join(tmp, "journal.jsonl")
    args = _Args(registry=registry_path, journal=journal_path,
                 step_id="s1", slot="after_route", context=context_path)
    buf1 = io.StringIO()
    with redirect_stdout(buf1):
        rc1 = _run_one(args)
    rows1 = _journal_rows(journal_path)
    buf2 = io.StringIO()
    with redirect_stdout(buf2):
        rc2 = _run_one(args)
    rows2 = _journal_rows(journal_path)
    return _report(
        "v13", "byte-identical green rerun adds no row",
        rc1 == RC_GREEN and rc2 == RC_GREEN and len(rows1) == 1
        and len(rows2) == 1 and rows1 == rows2,
        "rc0 twice, exactly one settled row",
        ["rc1=%d rc2=%d rows1=%d rows2=%d"
         % (rc1, rc2, len(rows1), len(rows2))])


def _vector_journal_diverge(tmp):
    """v14: settled green then fresh red on the SAME inputs = PL-C9.

    A flaky face plugin passes on its first call and fails on its second,
    so the second run carries the same input digest but a diverging
    verdict -- the C9 divergence family (resume replays settled entries).
    """
    _flaky = {"calls": 0}

    def flaky(context):
        _flaky["calls"] += 1
        if _flaky["calls"] > 1:
            raise RuntimeError("boom: second call diverges")
        return dict(context)

    register_face("plug-flaky", flaky)
    try:
        obj = _default_registry_obj()
        obj["slots"]["after_route"] = ["plug-flaky"]
        registry_path = os.path.join(tmp, "flaky-registry.json")
        _write_json(registry_path, obj)
        journal_path = os.path.join(tmp, "flaky-journal.jsonl")
        args = _Args(registry=registry_path, journal=journal_path,
                     step_id="s1", slot="after_route",
                     context=os.path.join(tmp, "ctx.json"))
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            rc1 = _run_one(args)
        buf2 = io.StringIO()
        try:
            with redirect_stdout(buf2):
                rc2 = _run_one(args)
        except SystemExit as exc:
            # the run CLI exits on journal divergence; that exit IS rc1
            rc2 = exc.code if isinstance(exc.code, int) else RC_FAULT
        rows = _journal_rows(journal_path)
        out2 = buf2.getvalue()
        ok = _report(
            "v14",
            "settled green then fresh red = PL-C9-REPLAY-DIVERGE, "
            "nothing appended",
            rc1 == RC_GREEN and rc2 == RC_RED and len(rows) == 1
            and rows[0]["verdict"] == "pass"
            and "PL-C9-REPLAY-DIVERGE" in out2
            and "plug-flaky" in out2,
            "rc0 then rc1, journal untouched at one pass row, diverge red "
            "printed",
            ["rc1=%d rc2=%d rows=%d" % (rc1, rc2, len(rows)), out2.strip()])
    finally:
        unregister_face("plug-flaky")
    return ok


def _vector_spec_contract():
    """v15: the five slot names equal engine/rwf_spec.py PLUGIN_SLOTS."""
    engine_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec_path = os.path.join(engine_dir, "rwf_spec.py")
    module_name = "rwf_spec_contract_probe"
    spec = importlib.util.spec_from_file_location(module_name, spec_path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
        ok = _report(
            "v15", "slot tuple identical to the spec face contract",
            tuple(module.PLUGIN_SLOTS) == PLUGIN_SLOTS,
            "engine/rwf_spec.py PLUGIN_SLOTS == registry PLUGIN_SLOTS",
            ["rwf_spec=%r" % (tuple(module.PLUGIN_SLOTS),)])
    finally:
        sys.modules.pop(module_name, None)
    return ok


def run_selftest():
    """Run the selftest vectors; rc0 iff every vector passes."""
    tmp = tempfile.mkdtemp(prefix="registry_selftest_")
    try:
        results = [
            _vector_shipped_green(),
            _vector_slots_keys(),
            _vector_kind(),
            _vector_entry_forms(),
            _vector_order_and_fail(tmp),
            _vector_builtin_fallback(tmp),
            _vector_journal(tmp),
            _vector_journal_diverge(tmp),
            _vector_spec_contract(),
        ]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


def _cmd_selftest(_args):
    return run_selftest()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="rwf-plugins/1 plugin registry and stage loader "
                    "(pure stdlib; the engine openness contract)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_validate = sub.add_parser(
        "validate", help="validate one registry JSON file")
    p_validate.add_argument("--registry", default=None,
                            help="path to registry JSON "
                                 "(default: registry.json next to this file)")
    p_validate.add_argument(
        "--journal", default=None,
        help="append-only journal JSONL (rows: step_id, registry_sha256, "
             "result_ref, verdict)")
    p_validate.add_argument("--step-id", default=None,
                            help="step identity carried on the journal row "
                                 "(required with --journal)")
    p_validate.set_defaults(func=_cmd_validate)
    p_run = sub.add_parser("run", help="run one stage through the registry")
    p_run.add_argument("--slot", required=True,
                       help="one of %s" % ", ".join(PLUGIN_SLOTS))
    p_run.add_argument("--context", default=None,
                       help="path to a JSON object holding the stage context")
    p_run.add_argument("--registry", default=None,
                       help="path to registry JSON "
                            "(default: registry.json next to this file)")
    p_run.add_argument("--journal", default=None,
                       help="append-only journal JSONL")
    p_run.add_argument("--step-id", default=None,
                       help="step identity carried on the journal row "
                            "(required with --journal)")
    p_run.set_defaults(func=_cmd_run)
    p_selftest = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector "
                         "passes")
    p_selftest.set_defaults(func=_cmd_selftest)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
