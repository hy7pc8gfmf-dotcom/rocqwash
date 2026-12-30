#!/usr/bin/env python3
# -*- coding: ascii -*-
"""rwf-wave/1 wave runner (engine face: rwf_run).

This face executes one validated wave spec of kind ``rwf-wave/1``.  It loads
the spec through ``rwf_spec`` (the validator face), replays an append-only
journal on start, executes gates as subprocess argv, dispatches seats to a
carrier face, closes the PRM chain when the spec enables it, and writes an
eight-section markdown receipt.  Pure stdlib, no network.  Subprocess is
used at exactly two sites: gate execution and PRM face invocation; every
other step is in-process.

Stage order (one wave run)
--------------------------
    1. intake          validate the spec via rwf_spec (fail-loud on reds)
    2. journal         append-only JSONL, one row per settled step
    3. resume          settled rows whose content_sha256 matches the fresh
                       step content are SKIPPED (replayed); others run
    4. gates           argv subprocess; stdout and stderr captured into two
                       separate spool files (stream mixing hid a coqchk
                       false negative once -- streams stay separate); rc is
                       compared against expect_rc (a nonzero exit code is a
                       value, not a harness failure); the subprocess runs
                       with cwd = the spec file's directory
    5. seats           ask_template rendered with path/id slots only
                       (paths-not-contents), handed to the carrier face
                       (registered plugin first, built-in fallback); the
                       built-in dry-run carrier settles model seats as
                       SKIPPED-honest and collects mechanical receipts from
                       the spool directory
    6. prm close       when spec.prm.enabled: invoke the faces prm_pack,
                       prm_route, prm_ledger via ``python -I`` subprocess
                       (pack assembled from the run's own artifacts), each
                       call experience appended as a nine-field five-class
                       feedback row; when disabled: skipped, honestly named
    7. receipt         eight-section markdown receipt to
                       engine/receipts/<wave-id>.md
    8. hooks           before_intake / after_route / ask_transform /
                       receipt_adjudicator / feedback_sink; resolution is
                       registered plugin first (engine/plugins/<face>.py or
                       a script path), built-in fallback second; a plugin
                       failure is fail-loud and named

Journal contract (append-only)
------------------------------
Path: ``<engine-dir>/journal/<wave-id>.jsonl`` (or --resume PATH).  One row
per settled step, exactly these five keys, all non-empty strings:

    {"step_id": ..., "kind": "intake" | "gate" | "seat" | "prm" | "receipt",
     "content_sha256": <hex of the step's deterministic content bytes>,
     "result_ref": "<engine-relative path>#<TAG>",
     "ts_kind": "first-local-timestamped-event"}

``ts_kind`` is a constant: the row is stamped at the first local event of
the step (its settlement).  No wall-clock value is baked anywhere -- a
replayable volume cannot carry volatile values (the official engine rejects
Date.now-style content at compile time; SKILL.md replay table).  Rows are
only ever appended; a byte-identical row is not appended twice; the last
row for a step_id is the current settlement.  A row that violates the
five-key contract is a fault, named by line number (a mixed volume is a
discipline breach; keep validator rows in a separate file).

Resume = replay: on start the journal is read into a settled map; a step
whose content_sha256 equals its settled row is SKIPPED-settled and its
settled result_ref is reused; a step whose content differs runs fresh and
appends a new row.  The receipt reports both counts honestly.

Tail recovery: a truncated half-row on the LAST journal line (a writer
crashed mid-write: no line terminator, not valid JSON) is not a contract
fault on the runner path.  It is quarantined byte-exact to
``<journal>.truncated``, dropped from the journal (the settled rows above
it keep their original bytes), and named by the red
``RW-C7-JOURNAL-TAIL-TRUNCATED`` whose human form carries the repair
procedure.  The run continues on the intact rows (resume can continue);
that run's verdict is RED so the repair is never silent.  A dry-run does
not repair: it faults on the truncated tail without touching the volume.
A COMPLETE row that violates the five-key contract stays a fault in both
modes (a bad settlement is never healed silently).

Feedback contract (PRM feedback law)
------------------------------------
Every PRM/MCP face call this runner makes lands one feedback row with
exactly nine fields (schema PRM-FEEDBACK v1.0; call_point / rubric_ver /
kind / what / evidence / suggestion / seat / actor / batch; kind from the
five-class vocabulary worked|broken|doc-gap|missing-feature|
feature-request).  Rows are appended to
``<engine-dir>/journal/<wave-id>.feedback.jsonl`` by the built-in
feedback_sink; a registered feedback_sink plugin receives the rows instead.

Pathology registry (family prefixes; two-form signature)
--------------------------------------------------------
    RED <code> field=<dotted-path> :: <human form>      (wave red, rc 1)
    FAULT <code> field=<dotted-path> :: <human form>    (tool fault, rc 2)

    RW-C7-*  contract/shape faults (spec rejected at intake, unresolved
             plugin/carrier/PRM face, unknown ask slot, journal row shape)
    RW-C9-*  replay divergences (deterministic content that differs from a
             settled row of the same spec generation)
    RW-E-*   execution faults (gate rc mismatch, spawn failure, timeout,
             PRM face nonzero rc, hook crash or red verdict)
    RW-D-*   engine discipline faults (non-ASCII derived filename)

Reserved spec fields (validator-checked, runner-not-enforced)
-------------------------------------------------------------
The validator face strict-checks spec fields this runner does not enforce;
the receipt (section 8) carries the reserved-fields table so no silent
guarantee is claimed:
    wave.budget             displayed/rendered only; no budget accounting
    phases[*].join          rendered into seat asks only; phases run in
                            declaration order, no join semantics enforced
    gates[*].capture_stderr both streams are always captured; flag ignored
    holes[*]                shape-checked only; never consumed

Exit codes
----------
    0  wave green (all gates matched, no red)
    1  wave red (RED lines printed; run continued far enough to report)
    2  tool-side fault (FAULT printed on stderr; never a spec red)

Spec reds at intake are a fault of the run (the wave cannot start): every
rwf_spec RED line is printed verbatim, then one FAULT line, rc 2.

Dry-run (--dry-run)
-------------------
Everything is planned and hashed (slots rendered, hooks resolved, PRM faces
resolved) but no gate, carrier execution, or PRM face is invoked and no
journal row is appended.  The receipt is written marked VERDICT=PLAN.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import shutil

FACE = "rwf_run"
RUNNER_VERSION = "1.0.0"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

TS_KIND = "first-local-timestamped-event"
JOURNAL_KEYS = ("step_id", "kind", "content_sha256", "result_ref", "ts_kind")
STEP_KINDS = ("intake", "gate", "seat", "prm", "receipt")

FEEDBACK_KEYS = ("call_point", "rubric_ver", "kind", "what", "evidence",
                 "suggestion", "seat", "actor", "batch")
FEEDBACK_KINDS = ("worked", "broken", "doc-gap", "missing-feature",
                  "feature-request")
FEEDBACK_CALL_POINTS = ("prm_pack", "prm_route", "prm_score", "prm_ledger",
                        "blind-judge", "L0-mechanical", "mcp-install", "other")

RECEIPT_SECTIONS = (
    "## 1. Intake",
    "## 2. Loaded faces and modules",
    "## 3. Journal and resume",
    "## 4. Gates",
    "## 5. Seats",
    "## 6. Mechanical receipts",
    "## 7. PRM close",
    "## 8. Evidence and not covered",
)

SECTION_RE = re.compile(r"^## [1-8]\. ")
SLOT_RE = re.compile(r"\{\{([A-Za-z0-9_.]+)\}\}")
SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


# --------------------------------------------------------------------------
# two-form reds and faults
# --------------------------------------------------------------------------

class Red(object):
    """One wave red: machine form (code + field) plus human form."""

    __slots__ = ("code", "field", "human")

    def __init__(self, code, field, human):
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "RED %s field=%s :: %s" % (self.code, self.field, self.human)


class Fault(Exception):
    """One tool-side fault; carries its two-form line and rc 2."""

    def __init__(self, code, field, human):
        Exception.__init__(self, human)
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "FAULT %s field=%s :: %s" % (self.code, self.field, self.human)


class SpecRejected(Exception):
    """The validator face rejected the spec; carries its red list."""

    def __init__(self, reds):
        Exception.__init__(self, "spec rejected by rwf_spec")
        self.reds = reds


def _clip(text, limit=72):
    text = " ".join(str(text).split())
    text = text.replace("::", ":")
    if len(text) > limit:
        text = text[:limit] + "..."
    return text


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def _rel(path, engine_dir):
    """Engine-relative forward-slash pointer, or the absolute path as-is."""
    anchor = os.path.abspath(engine_dir)
    abs_path = os.path.abspath(path)
    try:
        rel = os.path.relpath(abs_path, anchor)
    except ValueError:
        return abs_path.replace("\\", "/")
    if rel.startswith(".."):
        return abs_path.replace("\\", "/")
    return rel.replace("\\", "/")


def _safe_name(text):
    """ASCII filesystem-safe rendering of a spec-given name."""
    cleaned = SAFE_NAME_RE.sub("_", text)
    cleaned = cleaned.strip("._-")
    return cleaned or "unnamed"


def _load_module(name, path):
    """Import one module from an explicit file path (no sys.path use)."""
    if not os.path.isfile(path):
        raise Fault("RW-C7-MODULE-MISSING", name,
                    "module file does not exist: %s" % path)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Fault:
        raise
    except Exception as exc:
        raise Fault("RW-E-MODULE-IMPORT", name,
                    "import failed for %s: %s" % (path, _clip(exc)))
    return module


def _looks_like_path(entry):
    return ("/" in entry) or ("\\" in entry) or entry.endswith(".py")


# --------------------------------------------------------------------------
# journal (append-only; five-key rows; replay map)
# --------------------------------------------------------------------------

def _journal_quarantine_tail(path, tail_line, lineno):
    """Quarantine a truncated journal tail line and drop it from the file.

    The half-line is appended byte-exact to ``<path>.truncated`` (one
    LF-terminated line per recovery event, deduplicated); the journal is
    then rewritten without exactly that tail line -- the settled rows above
    it keep their original bytes (the append-only contract covers settled
    rows; an incomplete tail was never a settled row).  Returns the
    recovery event dict.
    """
    sidecar = path + ".truncated"
    tail_bytes = tail_line.encode("utf-8")
    event_line = tail_bytes if tail_bytes.endswith(b"\n") \
        else tail_bytes + b"\n"
    existing = b""
    if os.path.exists(sidecar):
        with open(sidecar, "rb") as handle:
            existing = handle.read()
    if event_line not in existing:
        with open(sidecar, "ab") as handle:
            handle.write(event_line)
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.endswith(tail_bytes):
        raise Fault("RW-C7-JOURNAL-ROW", "journal.tail=%d" % lineno,
                    "journal tail changed while recovering the truncated "
                    "line: %s" % path)
    with open(path, "wb") as handle:
        handle.write(data[:-len(tail_bytes)])
    return {"line": lineno, "sidecar": sidecar, "path": path,
            "text": _clip(tail_line, 72)}


def journal_read(path, recovery=None, recover_tail=False):
    """Read journal rows; [] when absent. Contract violations are faults.

    Tail recovery (recover_tail=True; the runner face uses it): when the
    file's LAST line is a truncated half-row -- no line terminator, not
    valid JSON, i.e. a writer crashed mid-write -- the line is quarantined
    byte-exact to ``<path>.truncated``, dropped from the journal, one
    recovery event dict is appended to ``recovery``, and the read proceeds
    over the intact rows (resume can continue).  With recover_tail=False
    the read stays strict: a truncated tail is the same RW-C7-JOURNAL-ROW
    fault as any other non-JSON line.  A COMPLETE row that violates the
    five-key contract is a fault in both modes (a bad settlement is never
    healed silently).
    """
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8", newline="") as handle:
        raw_lines = handle.readlines()
    if recover_tail and raw_lines \
            and not raw_lines[-1].endswith(("\n", "\r")) \
            and raw_lines[-1].strip():
        tail = raw_lines[-1]
        try:
            json.loads(tail.strip())
        except ValueError:
            event = _journal_quarantine_tail(path, tail, len(raw_lines))
            raw_lines = raw_lines[:-1]
            if recovery is not None:
                recovery.append(event)
    rows = []
    for lineno, raw_line in enumerate(raw_lines, 1):
        text = raw_line.strip()
        if not text:
            continue
        try:
            row = json.loads(text)
        except ValueError:
            raise Fault("RW-C7-JOURNAL-ROW", "journal.line=%d" % lineno,
                        "row %d is not JSON: %s" % (lineno, path))
        if not isinstance(row, dict) or set(row.keys()) != set(JOURNAL_KEYS):
            raise Fault(
                "RW-C7-JOURNAL-ROW", "journal.line=%d" % lineno,
                "row %d violates the five-key row contract (exactly %s): %s"
                % (lineno, ", ".join(JOURNAL_KEYS), path))
        for key in JOURNAL_KEYS:
            if not (isinstance(row.get(key), str) and row.get(key)):
                raise Fault(
                    "RW-C7-JOURNAL-ROW", "journal.line=%d.%s" % (lineno, key),
                    "row %d field %s must be a non-empty string: %s"
                    % (lineno, key, path))
        if row["kind"] not in STEP_KINDS:
            raise Fault("RW-C7-JOURNAL-ROW", "journal.line=%d.kind" % lineno,
                        "row %d kind %r is outside %s: %s"
                        % (lineno, row["kind"], str(STEP_KINDS), path))
        if row["ts_kind"] != TS_KIND:
            raise Fault(
                "RW-C7-JOURNAL-ROW", "journal.line=%d.ts_kind" % lineno,
                "row %d ts_kind %r must be the constant %r (a replayable "
                "volume carries no wall-clock values): %s"
                % (lineno, row["ts_kind"], TS_KIND, path))
        rows.append(row)
    return rows


def settled_map(rows):
    """Last row per step_id: the current settlement (append-only, later wins)."""
    settled = {}
    for row in rows:
        settled[row["step_id"]] = row
    return settled


def journal_append(path, row):
    """Append one row; a byte-identical row is never appended twice."""
    line = json.dumps(row, ensure_ascii=True) + "\n"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as handle:
            for existing in handle:
                if existing == line:
                    return False
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    # newline="\n": rows are LF-terminated on every platform (no CRLF
    # byte-face drift on Windows)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(line)
    return True


# --------------------------------------------------------------------------
# step executor (resume = replay; SKIP-settled when content hash matches)
# --------------------------------------------------------------------------

class StepBook(object):
    """Journal-backed step ledger for one run."""

    def __init__(self, journal_path, rows, dry_run):
        self.path = journal_path
        self.settled = settled_map(rows)
        self.dry_run = dry_run
        self.appended = 0
        self.skipped = []
        self.fresh = []

    def settle(self, step_id, kind, content_bytes, result_ref):
        """Settle one step; reuse the settled row when the hash matches.

        Returns (disposition, result_ref, content_sha256) where disposition
        is "skipped-settled" or "fresh".  In dry-run nothing is executed by
        the caller and nothing is appended here; the step is reported as a
        plan entry ("dry-plan").
        """
        digest = _sha256_hex(content_bytes)
        row = self.settled.get(step_id)
        if row is not None and row["content_sha256"] == digest:
            self.skipped.append({"step_id": step_id, "kind": kind,
                                 "result_ref": row["result_ref"],
                                 "content_sha256": digest})
            return "skipped-settled", row["result_ref"], digest
        if not self.dry_run:
            new_row = {"step_id": step_id, "kind": kind,
                       "content_sha256": digest, "result_ref": result_ref,
                       "ts_kind": TS_KIND}
            if journal_append(self.path, new_row):
                self.appended += 1
            self.fresh.append({"step_id": step_id, "kind": kind,
                               "result_ref": result_ref,
                               "content_sha256": digest})
            return "fresh", result_ref, digest
        return "dry-plan", result_ref, digest

    def settled_match(self, step_id, content_bytes):
        """Settled row whose content hash equals this content, or None."""
        digest = _sha256_hex(content_bytes)
        row = self.settled.get(step_id)
        if row is not None and row["content_sha256"] == digest:
            return row
        return None

    def counts(self):
        return {"settled_rows": len(self.settled),
                "skipped_settled": len(self.skipped),
                "fresh_steps": len(self.fresh),
                "rows_appended": self.appended}


# --------------------------------------------------------------------------
# engine layout
# --------------------------------------------------------------------------

def engine_paths(engine_dir):
    journal_dir = os.path.join(engine_dir, "journal")
    receipts_dir = os.path.join(engine_dir, "receipts")
    spool_root = os.path.join(engine_dir, "spool")
    return {"engine": engine_dir, "journal_dir": journal_dir,
            "receipts_dir": receipts_dir, "spool_root": spool_root}


def _ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)


# --------------------------------------------------------------------------
# hooks (registry first: engine/plugins/<face>.py or script path;
#       built-in fallback second; failure is fail-loud and named)
# --------------------------------------------------------------------------

def _builtin_route_logger(ctx):
    line = ("route wave=%s seats=%d skipped=%d"
            % (ctx["wave_id"], ctx["seats_total"], ctx["seats_skipped"]))
    route_log = os.path.join(ctx["spool_dir"], "route.log")
    with open(route_log, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return {"verdict": "ok", "note": line}


def _builtin_receipt_face(ctx):
    text = ctx.get("receipt_text", "")
    headings = [ln for ln in text.splitlines() if SECTION_RE.match(ln)]
    if headings != list(RECEIPT_SECTIONS):
        return {"verdict": "red",
                "note": "receipt does not carry the eight section headings "
                        "in order; found %d: %s"
                        % (len(headings), "; ".join(headings[:8]))}
    return {"verdict": "ok", "note": "eight sections present in order"}


def _builtin_feedback_jsonl(ctx):
    rows = ctx.get("feedback_rows", [])
    if not rows:
        return {"verdict": "ok", "note": "no feedback rows to sink (honest "
                "empty volume, nothing fabricated)"}
    path = ctx["feedback_path"]
    written = 0
    for row in rows:
        if not isinstance(row, dict) or set(row.keys()) != set(FEEDBACK_KEYS):
            raise Fault("RW-C7-FEEDBACK-ROW", "feedback_sink",
                        "feedback row violates the nine-key contract: %s"
                        % _clip(sorted(row.keys()) if isinstance(row, dict)
                                else row))
        for key in FEEDBACK_KEYS:
            value = row.get(key)
            if not isinstance(value, str):
                raise Fault("RW-C7-FEEDBACK-ROW",
                            "feedback_sink.%s" % key,
                            "feedback field %s must be a string" % key)
            if key != "suggestion" and not value:
                # suggestion is the one field the schema allows empty on a
                # worked row (PRM-FEEDBACK v1.0 section 2)
                raise Fault("RW-C7-FEEDBACK-ROW",
                            "feedback_sink.%s" % key,
                            "feedback field %s must be a non-empty string" % key)
        if row["kind"] not in FEEDBACK_KINDS:
            raise Fault("RW-C7-FEEDBACK-ROW", "feedback_sink.kind",
                        "kind %r outside the five-class vocabulary %s"
                        % (row["kind"], str(FEEDBACK_KINDS)))
        if row["call_point"] not in FEEDBACK_CALL_POINTS:
            raise Fault("RW-C7-FEEDBACK-ROW", "feedback_sink.call_point",
                        "call_point %r outside %s"
                        % (row["call_point"], str(FEEDBACK_CALL_POINTS)))
        line = json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n"
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as handle:
                if any(existing == line for existing in handle):
                    continue
        # newline="\n": feedback rows are LF-terminated on every platform
        # (no CRLF byte-face drift on Windows)
        with open(path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(line)
        written += 1
    return {"verdict": "ok",
            "note": "appended %d feedback row(s) to %s" % (written, _rel(path, ctx["engine_dir"]))}


BUILTIN_HOOKS = {
    "intake-note": lambda ctx: {"verdict": "ok",
                                "note": "before_intake builtin: nothing to do"},
    "route-logger": _builtin_route_logger,
    "ask-identity": lambda ctx: {"verdict": "ok",
                                 "note": "ask_transform builtin: identity"},
    "receipt-face": _builtin_receipt_face,
    "feedback-jsonl": _builtin_feedback_jsonl,
}


def _run_hooks(slot, entries, ctx, spec_dir, invoke=True):
    """Run one hook slot; resolution registry-first, built-in fallback.

    With invoke=False (dry-run) the plugin is resolved and shape-checked but
    not called: planning must not pay hook side effects.
    """
    notes = []
    engine_dir = ctx["engine_dir"]
    for i, entry in enumerate(entries):
        field = "plugins.%s[%d]" % (slot, i)
        if _looks_like_path(entry):
            path = entry if os.path.isabs(entry) else os.path.join(spec_dir, entry)
            if not os.path.isfile(path):
                raise Fault("RW-C7-PLUGIN-MISSING", field,
                            "plugin script vanished since intake: %s" % path)
            module = _load_module("rwf_plugin_%s_%d" % (slot, i), path)
            provenance = "script-path"
        else:
            registry = os.path.join(engine_dir, "plugins", "%s.py" % entry)
            if os.path.isfile(registry):
                module = _load_module("rwf_plugin_%s" % entry, registry)
                provenance = "registry"
            elif entry in BUILTIN_HOOKS:
                module = None
                provenance = "builtin"
            else:
                raise Fault("RW-C7-PLUGIN-UNRESOLVED", field,
                            "face name %r resolves neither through the "
                            "plugin registry (%s) nor a built-in (%s)"
                            % (entry, registry,
                               ", ".join(sorted(BUILTIN_HOOKS))))
        hook = getattr(module, "HOOK", None) if module is not None \
            else BUILTIN_HOOKS[entry]
        if not callable(hook):
            raise Fault("RW-E-HOOK-SHAPE", field,
                        "plugin %r exposes no callable HOOK" % entry)
        if not invoke:
            notes.append({"slot": slot, "entry": entry, "provenance": provenance,
                          "verdict": "ok",
                          "note": "resolved, not invoked (dry-run)"})
            continue
        try:
            outcome = hook(ctx)
        except Fault:
            raise
        except Exception as exc:
            raise Fault("RW-E-HOOK-CRASH", field,
                        "plugin %r (%s) crashed: %s" % (entry, provenance,
                                                        _clip(exc)))
        if not isinstance(outcome, dict) or \
                outcome.get("verdict") not in ("ok", "red"):
            raise Fault("RW-E-HOOK-SHAPE", field,
                        "plugin %r returned %r; the hook contract is a dict "
                        "with verdict ok|red" % (entry, _clip(outcome)))
        notes.append({"slot": slot, "entry": entry, "provenance": provenance,
                      "verdict": outcome["verdict"],
                      "note": str(outcome.get("note", ""))})
        if outcome["verdict"] == "red":
            ctx["reds"].append(Red("RW-C7-HOOK-RED", field,
                                   "plugin %r (%s) returned red: %s"
                                   % (entry, provenance, outcome.get("note", ""))))
    return notes


# --------------------------------------------------------------------------
# carrier (registered plugin first: engine/plugins/carrier.py;
#          built-in fallback: engine/carriers/dry_run.py)
# --------------------------------------------------------------------------

def _resolve_carrier(carrier_name, ctx):
    engine_dir = ctx["engine_dir"]
    registry = os.path.join(engine_dir, "plugins", "carrier.py")
    if os.path.isfile(registry):
        module = _load_module("rwf_carrier_registry", registry)
        names = tuple(getattr(module, "CARRIER_NAMES", ()))
        if carrier_name in names:
            return module, "registry (%s)" % _rel(registry, engine_dir)
    builtin = os.path.join(engine_dir, "carriers", "dry_run.py")
    module = _load_module("rwf_carrier_builtin", builtin)
    if carrier_name in tuple(getattr(module, "CARRIER_NAMES", ())):
        return module, "builtin (%s)" % _rel(builtin, engine_dir)
    raise Fault("RW-C7-CARRIER-UNRESOLVED", "wave.carrier",
                "carrier %r resolves neither through the registry (%s) nor "
                "the built-in carrier names %s"
                % (carrier_name, registry,
                   str(tuple(getattr(module, "CARRIER_NAMES", ())))))


# --------------------------------------------------------------------------
# stage 4: gates (argv subprocess; both streams captured separately)
# --------------------------------------------------------------------------

def _run_gate(gate, phase_name, spool_gates, timeout, spec_dir):
    """Execute one gate; returns (rc, stdout_path, stderr_path, tail).

    Streams go into two separate files -- a combined capture once hid a
    coqchk false negative behind the success stream.  The subprocess runs
    with cwd = the spec file's directory; the spec path is injected
    explicitly at the call site (the old ``_spec_path`` gate key was never
    written by any caller and the validator strict-keys gate objects, so
    reading it was dead code).
    """
    stem = "%s-%s" % (_safe_name(phase_name), _safe_name(gate["name"]))
    stdout_path = os.path.join(spool_gates, stem + ".stdout.txt")
    stderr_path = os.path.join(spool_gates, stem + ".stderr.txt")
    try:
        proc = subprocess.run(
            gate["cmd"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=spec_dir,
            timeout=timeout,
        )
    except OSError as exc:
        raise Fault("RW-E-GATE-SPAWN", "gates.%s.cmd" % gate["name"],
                    "spawn failed for argv %s: %s"
                    % (_clip(" ".join(gate["cmd"])), _clip(exc)))
    except subprocess.TimeoutExpired as exc:
        raise Fault("RW-E-GATE-TIMEOUT", "gates.%s" % gate["name"],
                    "gate exceeded the %ds cap (argv %s); raise the cap or "
                    "fix the gate, never widen it silently"
                    % (timeout, _clip(" ".join(gate["cmd"]))))
    with open(stdout_path, "wb") as handle:
        handle.write(proc.stdout)
    with open(stderr_path, "wb") as handle:
        handle.write(proc.stderr)
    tail = _clip(proc.stderr.decode("utf-8", "replace")) if proc.stderr else ""
    return proc.returncode, stdout_path, stderr_path, tail


# --------------------------------------------------------------------------
# stage 5: seats (render ask with path/id slots only; carrier dispatch)
# --------------------------------------------------------------------------

def render_ask(template, slots, field):
    """Substitute {{slot}} tokens; an unknown token is a named wave red."""
    def substitute(match):
        token = match.group(1)
        if token not in slots:
            raise _SlotUnknown(field, token)
        return str(slots[token])
    try:
        return SLOT_RE.sub(substitute, template)
    except _SlotUnknown as exc:
        raise exc


class _SlotUnknown(Exception):
    def __init__(self, field, token):
        Exception.__init__(self, token)
        self.field = field
        self.token = token


def collect_mechanical_receipts(spool_dir):
    """Collect *.receipt.json files dropped into the spool (paths only)."""
    found = []
    for root, _dirs, files in os.walk(spool_dir):
        for name in sorted(files):
            if name.endswith(".receipt.json"):
                path = os.path.join(root, name)
                with open(path, "rb") as handle:
                    digest = _sha256_hex(handle.read())
                found.append({"path": _rel(path, os.path.dirname(spool_dir)),
                              "abs": path, "sha256": digest})
    return found


# stage 5b entry gate: the zeroth-step declaration validator (mount B
# item B-2 of wave RW-UPG8-20261225, the D-7 fix).  The intake face
# stamps every ask with a declaration template that promises a
# mechanical rejection; until this gate the promise had no machine
# behind it (the D-7 recon: zero parsing, zero md5 check, zero rejection
# code repo-wide).  The gate rides the reply-consumption stage entry:
# only seats whose reply the carrier actually consumed (disposition
# "executed") are checked, so dry-run and skipped-honest seats - and
# every historical wave that never lands a reply - are untouched.

ZEROTH_DECL_ENV = "ROCWASH_ZEROTH_DECL_ENFORCE"
ZEROTH_DECL_SKILLS_DIR_ENV = "ROCWASH_SKILLS_DIR"


def _find_typed_result(results_dir, seat_name):
    """Locate the seat's typed result (zcode-seat-result/2 writer shape:
    <results>/<seat>.receipt.json; a suffix variant is tolerated and
    named).  None when absent."""
    if not os.path.isdir(results_dir):
        return None
    suffix = ".receipt.json"
    for name in sorted(os.listdir(results_dir)):
        if not name.endswith(suffix):
            continue
        stem = name[:-len(suffix)]
        if stem == seat_name or stem.startswith(seat_name + "-"):
            return os.path.join(results_dir, name)
    return None


def _zeroth_decl_gate(ctx, spool_dir):
    """Enforce the zeroth-step declaration on every consumed seat reply.

    Read-only: the reply text comes from the seat's typed result
    standards field and the only disk reads are that file and the
    SKILL.md faces under the env-pinned skills dir.  Zero network.

    Env contract:
        ROCWASH_ZEROTH_DECL_ENFORCE   "0" disables the gate entirely
                                      (the historical-wave off switch);
                                      any other value or absent = on
                                      (the INPUT default: missing
                                      declaration refusal is on)
        ROCWASH_SKILLS_DIR            the skills directory holding
                                      <name>/SKILL.md; absent = the
                                      validator's own resolution chain
                                      applies (env, then the running
                                      repository's own skills/ tree, a
                                      repo-relative derivation - the
                                      skill_md5 reconciliation is
                                      therefore default-on; no
                                      machine-pinned absolute path, the
                                      path-law v0.6(3) precedent)

    A violation is a wave red (RW-C7-SEAT-ZEROTH-DECL) carrying the
    validator's typed code; a warning lands in feedback_notes and never
    blocks.  A red here is a wave rc 1 (run_wave returns RC_RED on any
    red): the consumed reply is refused into the rework direction, never
    waved through.
    """
    if os.environ.get(ZEROTH_DECL_ENV, "1").strip() == "0":
        ctx["feedback_notes"].append(
            "zeroth-decl gate disabled by %s=0 (not enforced this wave)"
            % ZEROTH_DECL_ENV)
        return
    consumed = [r for r in ctx["seat_records"]
                if r["disposition"] == "executed"]
    if not consumed:
        return
    module = _load_module(
        "rwf_zeroth_decl_check",
        os.path.join(ctx["engine_dir"], "plugins", "zeroth_decl_check.py"))
    skills_dir = module.resolve_skills_dir(
        os.environ.get(ZEROTH_DECL_SKILLS_DIR_ENV))
    results_dir = os.path.join(spool_dir, "results")
    for record in consumed:
        seat_name = record["name"]
        field = "phases.seats[name=%s]" % seat_name
        typed_path = _find_typed_result(results_dir, seat_name)
        if typed_path is None:
            ctx["reds"].append(Red(
                "RW-C7-SEAT-ZEROTH-DECL", field,
                "the carrier consumed seat %r with no typed result under "
                "%s; the zeroth-step declaration template was stamped on "
                "its ask and no declaration came back (the D-7 fix: the "
                "promise is machine-enforced as of this gate)"
                % (seat_name, results_dir)))
            continue
        try:
            with open(typed_path, "rb") as handle:
                obj = json.loads(handle.read().decode("utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            ctx["reds"].append(Red(
                "RW-C7-SEAT-ZEROTH-DECL", field + ".typed-result",
                "typed result %s unreadable or not JSON: %s"
                % (typed_path, _clip(exc))))
            continue
        standards = obj.get("standards") if isinstance(obj, dict) else None
        if not (isinstance(standards, str) and standards.strip()):
            ctx["reds"].append(Red(
                "RW-C7-SEAT-ZEROTH-DECL", field + ".standards",
                "typed result %s carries no standards text; the "
                "zeroth-step declaration was not made (E-ZEROTH-DECL-"
                "ABSENT)" % typed_path))
            continue
        document = module.enforce_reply(standards, skills_dir=skills_dir)
        for violation in document["violations"]:
            ctx["reds"].append(Red(
                "RW-C7-SEAT-ZEROTH-DECL", field + ".standards",
                "%s: %s" % (violation["code"], violation["detail"])))
        for warning in document["warnings"]:
            ctx["feedback_notes"].append(
                "zeroth-decl warning for seat %r: %s: %s"
                % (seat_name, warning["code"], warning["detail"]))


def _parse_gate_tag(tag):
    """Parse a settled gate result_ref tag 'RC=<n>/EXPECT=<m>/<VERDICT>'."""
    rc, expect, verdict, stdout_rel = -1, -1, False, ""
    parts = tag.split("/")
    for part in parts:
        if part.startswith("RC="):
            try:
                rc = int(part[3:])
            except ValueError:
                rc = -1
        elif part.startswith("EXPECT="):
            try:
                expect = int(part[7:])
            except ValueError:
                expect = -1
        elif part == "MATCH":
            verdict = True
    if parts and not parts[0].startswith(("RC=", "EXPECT=")):
        stdout_rel = parts[0]
    return {"rc": rc, "expect": expect, "match": verdict,
            "stdout_rel": stdout_rel}


# --------------------------------------------------------------------------
# stage 6: PRM close (faces via python -I subprocess; feedback rows)
# --------------------------------------------------------------------------

PRM_FACE_NAMES = ("prm_pack", "prm_route", "prm_ledger")


def resolve_prm_faces(prm_faces_dir, engine_dir):
    """Resolve the three PRM face scripts; registry file may name them."""
    search = []
    if prm_faces_dir:
        search.append(("option --prm-faces", prm_faces_dir))
    registry = os.path.join(engine_dir, "plugins", "prm_faces.json")
    if os.path.isfile(registry):
        try:
            with open(registry, "r", encoding="utf-8") as handle:
                table = json.load(handle)
        except ValueError as exc:
            raise Fault("RW-C7-PRM-FACE-REGISTRY",
                        "plugins.prm_faces.json",
                        "registry file is not valid JSON: %s" % _clip(exc))
        base = os.path.dirname(registry)
        paths = {}
        for name in PRM_FACE_NAMES:
            named = table.get(name)
            if isinstance(named, str) and named:
                candidate = named if os.path.isabs(named) \
                    else os.path.join(base, named)
                if os.path.isfile(candidate):
                    paths[name] = (candidate, "registry %s" % _rel(registry, engine_dir))
        if len(paths) == len(PRM_FACE_NAMES):
            return paths
        search.append(("registry plugins/prm_faces.json", base))
    if prm_faces_dir:
        paths = {}
        for name in PRM_FACE_NAMES:
            candidate = os.path.join(prm_faces_dir, "%s.py" % name)
            if os.path.isfile(candidate):
                paths[name] = (candidate, "--prm-faces %s" % prm_faces_dir)
        if len(paths) == len(PRM_FACE_NAMES):
            return paths
    raise Fault("RW-C7-PRM-FACE-UNRESOLVED", "prm",
                "PRM faces %s not found; searched: %s (spec.prm.enabled "
                "is true, so an honest skip is not available)"
                % (str(PRM_FACE_NAMES), "; ".join("%s=%s" % s for s in search)
                   or "no search roots given"))


def _run_prm_face(face_path, argv, spool_prm, engine_dir):
    """Invoke one PRM face via python -I; returns (rc, out_path, tail)."""
    out_path = os.path.join(spool_prm, "%s.rc.txt" % os.path.basename(face_path))
    cmd = [sys.executable, "-I", face_path] + argv
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=300)
    except OSError as exc:
        raise Fault("RW-E-PRM-SPAWN", "prm.%s" % os.path.basename(face_path),
                    "spawn failed for %s: %s" % (_clip(" ".join(cmd)), _clip(exc)))
    except subprocess.TimeoutExpired:
        raise Fault("RW-E-PRM-TIMEOUT", "prm.%s" % os.path.basename(face_path),
                    "face call exceeded the 300s cap: %s" % _clip(" ".join(cmd)))
    with open(out_path, "wb") as handle:
        handle.write(b"CMD " + " ".join(cmd).encode("utf-8", "replace")
                     + b"\nRC=%d\n--- stdout ---\n" % proc.returncode
                     + proc.stdout + b"--- stderr ---\n" + proc.stderr)
    tail = proc.stderr.decode("utf-8", "replace").strip()
    if not tail:
        tail = proc.stdout.decode("utf-8", "replace").strip()
    return proc.returncode, out_path, tail


def _feedback_row(call_point, rubric_ver, kind, what, evidence, suggestion,
                  wave_id):
    return {"call_point": call_point, "rubric_ver": rubric_ver,
            "kind": kind, "what": what, "evidence": evidence,
            "suggestion": suggestion, "seat": "rwf-run-engine",
            "actor": "rocqwash-engine", "batch": wave_id}


def build_pack_spec(spec, ctx, journal_path):
    """Assemble the PRM pack spec from the run's own artifacts.

    Evidence pins quote real bytes (journal first line, gate capture first
    line, first rendered ask first line) with a resolve map of logical
    names; md5 pins carry the same files' digests.  No wound deltas are
    claimed (post_deltas omitted): a mechanical runner claims no advance.
    """
    resolve = {}
    evidence = []
    evidence_md5 = []

    def pin(logical, path, note):
        resolve[logical] = os.path.abspath(path)
        with open(path, "rb") as handle:
            data = handle.read()
        digest = hashlib.md5(data).hexdigest()
        evidence_md5.append({"file": logical, "md5": digest})
        lines = data.decode("utf-8", "replace").splitlines()
        if not lines:
            return
        evidence.append({"file": logical, "line": 1, "text": lines[0],
                         "note": note})

    pin("journal", journal_path, "first settled journal row of this wave")
    for gate in [g for g in ctx.get("gate_evidence", [])
                 if g.get("stdout_path")][:2]:
        pin("gate-%s" % _safe_name(gate["name"]), gate["stdout_path"],
            "captured stdout of gate %s" % gate["name"])
    for seat in ctx.get("seat_asks", [])[:2]:
        pin("ask-%s" % _safe_name(seat["name"]), seat["ask_path"],
            "rendered ask of seat %s" % seat["name"])
    if not evidence:
        raise Fault("RW-C7-PRM-PACK-EMPTY", "prm.prm_pack",
                    "no quotable artifact exists to build an evidence pack")
    gates_state = {}
    for gate in ctx.get("gate_evidence", []):
        gates_state[_safe_name(gate["name"])] = \
            "green" if gate["match"] else "red"
    return {
        "chain": {"chain_id": spec["wave"]["id"], "chain_type": "wave",
                  "step_no": 1, "round": 0},
        "pre_state": {"open_wounds": [], "gates_state": gates_state,
                      "prior_scores": [], "round_history": []},
        "action": {
            "diff_hunks": [],
            "recipe_step_ref": "rwf-wave/1 runner receipt assembly "
                               "(engine/rwf_run.py stages 1-7)",
            "auth_span": {"span": "engine journal rows, gate captures and "
                                  "rendered asks of this wave only", "ok": True},
        },
        "evidence": evidence,
        "evidence_md5": evidence_md5,
        "resolve": resolve,
    }


# --------------------------------------------------------------------------
# stage 7: receipt (eight sections; adjudicated before it counts)
# --------------------------------------------------------------------------

def build_receipt(spec, ctx, book, receipts_found, notes, verdict):
    """Assemble the deterministic eight-section markdown receipt."""
    wave = spec["wave"]
    prm = spec["prm"]
    lines = []
    lines.append("# rwf-run receipt %s" % wave["id"])
    lines.append("")
    lines.append("VERDICT=%s runner=%s/%s" % (verdict, FACE, RUNNER_VERSION))
    lines.append("")

    lines.append(RECEIPT_SECTIONS[0])
    lines.append("- spec: %s" % _rel(ctx["spec_path"], ctx["engine_dir"]))
    lines.append("- spec sha256: %s" % ctx["spec_sha256"])
    lines.append("- wave: id=%s version=%s budget=%s carrier=%s"
                 % (wave["id"], wave["version"], wave["budget"], wave["carrier"]))
    lines.append("- prm: enabled=%s rubric_ver=%s domain=%s"
                 % (prm["enabled"], prm["rubric_ver"], prm["domain"]))
    lines.append("")

    lines.append(RECEIPT_SECTIONS[1])
    lines.append("- validator face: rwf_spec.py (loaded by path; in-process "
                 "validate_file, no subprocess)")
    for note in notes:
        lines.append("- hook %s entry %r: %s -- %s"
                     % (note["slot"], note["entry"], note["provenance"],
                        note["note"]))
    lines.append("- carrier: %s (%s)" % (wave["carrier"], ctx.get("carrier_provenance", "unset")))
    lines.append("")

    lines.append(RECEIPT_SECTIONS[2])
    counts = book.counts()
    lines.append("- journal: %s" % _rel(book.path, ctx["engine_dir"]))
    lines.append("- settled rows read: %d; skipped-settled steps: %d; "
                 "fresh steps: %d; rows appended this run: %d"
                 % (counts["settled_rows"], counts["skipped_settled"],
                    counts["fresh_steps"], counts["rows_appended"]))
    lines.append("- these counts are taken before the receipt row of this "
                 "run settles (the receipt hashes its own bytes); the final "
                 "RUN line on stdout carries the post-receipt totals")
    for entry in ctx.get("journal_recovery", []):
        lines.append("- tail-truncated line %d quarantined to %s "
                     "(RW-C7-JOURNAL-TAIL-TRUNCATED; repaired on read)"
                     % (entry["line"],
                        _rel(entry["sidecar"], ctx["engine_dir"])))
    for entry in book.skipped:
        lines.append("  - SKIPPED-settled %s (%s) -> %s"
                     % (entry["step_id"], entry["kind"], entry["result_ref"]))
    for entry in book.fresh:
        lines.append("  - FRESH %s (%s) -> %s"
                     % (entry["step_id"], entry["kind"], entry["result_ref"]))
    if ctx.get("dry_run"):
        lines.append("- dry-run: nothing was executed, nothing appended")
    lines.append("")

    lines.append(RECEIPT_SECTIONS[3])
    if not ctx.get("gate_evidence"):
        lines.append("- no gates declared in this wave")
    for gate in ctx.get("gate_evidence", []):
        if ctx.get("dry_run"):
            lines.append("- %s / %s: not executed (dry-run plan); expect_rc=%d"
                         % (gate["phase"], gate["name"], gate["expect_rc"]))
            continue
        verdict_word = "MATCH" if gate["match"] else "MISMATCH"
        lines.append("- %s / %s: rc=%d expect_rc=%d %s"
                     % (gate["phase"], gate["name"], gate["rc"],
                        gate["expect_rc"], verdict_word))
        if gate.get("stdout_path") is None:
            lines.append("  - settled row replayed; result_ref=%s"
                         % gate.get("settled_ref", "unknown"))
        else:
            lines.append("  - stdout: %s (%d bytes); stderr: %s (%d bytes)"
                         % (_rel(gate["stdout_path"], ctx["engine_dir"]),
                            gate["stdout_bytes"],
                            _rel(gate["stderr_path"], ctx["engine_dir"]),
                            gate["stderr_bytes"]))
    lines.append("")

    lines.append(RECEIPT_SECTIONS[4])
    for seat in ctx.get("seat_records", []):
        lines.append("- %s / %s: %s (%s)"
                     % (seat["phase"], seat["name"], seat["disposition"],
                        seat["note"]))
        lines.append("  - ask: %s sha256=%s"
                     % (_rel(seat["ask_path"], ctx["engine_dir"]),
                        seat["sha256"]))
    if not ctx.get("seat_records"):
        lines.append("- no seats declared in this wave")
    lines.append("")

    lines.append(RECEIPT_SECTIONS[5])
    if receipts_found:
        for item in receipts_found:
            lines.append("- %s sha256=%s" % (item["path"], item["sha256"]))
    else:
        lines.append("- none found in the spool directory (honest empty set)")
    lines.append("")

    lines.append(RECEIPT_SECTIONS[6])
    if not prm["enabled"]:
        lines.append("- skipped honestly: spec.prm.enabled=false; no face "
                     "was invoked and no verdict is claimed")
    elif ctx.get("dry_run"):
        lines.append("- dry-run: faces resolved but not invoked")
        for name, (path, provenance) in ctx.get("prm_faces", {}).items():
            lines.append("  - %s: %s (%s)" % (name, _rel(path, ctx["engine_dir"]), provenance))
    else:
        for rec in ctx.get("prm_records", []):
            lines.append("- %s: rc=%d ref=%s" % (rec["face"], rec["rc"], rec["result_ref"]))
            if rec.get("tail"):
                lines.append("  - face output tail: %s" % rec["tail"])
    feedback = ctx.get("feedback_notes", [])
    if feedback:
        for note in feedback:
            lines.append("- feedback_sink: %s" % note)
    else:
        lines.append("- feedback rows: none (no PRM/MCP face call was made)")
    lines.append("")

    lines.append(RECEIPT_SECTIONS[7])
    for red in ctx["reds"]:
        lines.append("- %s" % red.line())
    if not ctx["reds"]:
        lines.append("- no wave reds")
    gates_run = sum(1 for g in ctx.get("gate_evidence", [])
                    if g.get("stdout_path") is not None)
    prm_run = sum(1 for rec in ctx.get("prm_records", [])
                  if rec.get("disposition") != "skipped-settled")
    lines.append("- subprocesses this run actually paid: gates=%d "
                 "prm_faces=%d (replayed settled steps paid nothing; "
                 "dry-run pays nothing)"
                 % (gates_run, prm_run))
    lines.append("- not covered: model seats were dispatched to the %s "
                 "carrier and are settled SKIPPED-honest, not executed"
                 % wave["carrier"])
    lines.append("- reserved-not-enforced: the validator face strict-checks "
                 "these spec fields; this runner does not enforce them "
                 "(no silent guarantees):")
    lines.append("  - wave.budget: displayed in section 1 and rendered as "
                 "the {{wave.budget}} slot; no budget accounting is "
                 "performed")
    lines.append("  - phases[*].join: rendered into seat asks as the "
                 "{{phase.join}} slot; phases run in declaration order and "
                 "no barrier/pipeline join semantics are enforced")
    lines.append("  - gates[*].capture_stderr: this runner always captures "
                 "both streams into separate files; the flag changes "
                 "nothing")
    lines.append("  - holes[*]: shape-checked by the validator; this runner "
                 "never reads them (no user-fill substitution)")
    if ctx.get("missing_spool"):
        lines.append("- settled evidence missing on disk: %s"
                     % "; ".join(ctx["missing_spool"]))
    lines.append("")
    return "\n".join(lines)


def _write_receipt(receipts_dir, wave_id, text):
    base = _safe_name(wave_id)
    if base != wave_id:
        raise Fault("RW-D-NONASCII-PATH", "wave.id",
                    "wave id %r is not a safe ASCII filename" % wave_id)
    path = os.path.join(receipts_dir, "%s.md" % wave_id)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


# --------------------------------------------------------------------------
# orchestration
# --------------------------------------------------------------------------

def _load_spec_face(engine_dir):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "rwf_spec.py")
    return _load_module("rwf_spec", path)


def run_wave(spec_path, engine_dir=None, journal_path=None, dry_run=False,
             gate_timeout=600, prm_faces_dir=None, prm_ledger_path=None):
    """Run one wave; returns the summary dict (see module docstring)."""
    engine_dir = engine_dir or os.path.dirname(os.path.abspath(__file__))
    paths = engine_paths(engine_dir)
    spec_path = os.path.abspath(spec_path)
    try:
        with open(spec_path, "rb") as handle:
            spec_bytes = handle.read()
    except OSError as exc:
        raise Fault("RW-C7-SPEC-UNREADABLE", "spec", str(exc))
    spec_sha = _sha256_hex(spec_bytes)
    try:
        spec = json.loads(spec_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise Fault("RW-C7-SPEC-UNPARSEABLE", "spec",
                    "spec bytes are not valid UTF-8 JSON: %s" % _clip(exc))

    ctx = {"engine_dir": engine_dir, "spec_path": spec_path,
           "spec_sha256": spec_sha, "dry_run": dry_run, "reds": [],
           "gate_evidence": [], "seat_records": [], "prm_records": [],
           "feedback_notes": [], "missing_spool": [], "hooks": [],
           "wave_id": None}
    plugins = spec.get("plugins") if isinstance(spec.get("plugins"), dict) \
        else {}

    # stage 8a: before_intake hooks (entries from the raw spec; a malformed
    # spec body is caught by the validator in a moment)
    entries = plugins.get("before_intake") if isinstance(
        plugins.get("before_intake"), list) else []
    ctx["hooks"].extend(_run_hooks("before_intake", entries, ctx,
                                   os.path.dirname(spec_path),
                                   invoke=not dry_run))

    # stage 1: intake through the validator face (fail-loud)
    spec_face = _load_spec_face(engine_dir)
    _rc, reds = spec_face.validate_file(spec_path)
    if reds:
        raise SpecRejected(reds)
    wave_id = spec["wave"]["id"]
    ctx["wave_id"] = wave_id

    journal_path = journal_path or os.path.join(paths["journal_dir"],
                                                "%s.jsonl" % wave_id)
    ctx["journal_path"] = journal_path
    # tail recovery is a repair side effect on the volume; a dry-run must
    # stay side-effect free, so in dry-run the strict read faults on a
    # truncated tail instead of repairing it
    journal_recovery = []
    rows = journal_read(journal_path, recovery=journal_recovery,
                        recover_tail=not dry_run)
    for event in journal_recovery:
        ctx.setdefault("journal_recovery", []).append(event)
        ctx["reds"].append(Red(
            "RW-C7-JOURNAL-TAIL-TRUNCATED",
            "journal.line=%d" % event["line"],
            "journal %s ends in a truncated half-row (a writer crashed "
            "mid-write); the line was quarantined byte-exact to %s and the "
            "journal now ends at the last intact row; repair: inspect the "
            "sidecar line and settle or discard it out of band, then "
            "re-run -- resume continues from the intact rows"
            % (journal_path, _rel(event["sidecar"], engine_dir))))
    book = StepBook(journal_path, rows, dry_run)

    spool_dir = os.path.join(paths["spool_root"], wave_id)
    spool_asks = os.path.join(spool_dir, "asks")
    spool_gates = os.path.join(spool_dir, "gates")
    spool_prm = os.path.join(spool_dir, "prm")
    for directory in (paths["journal_dir"], paths["receipts_dir"], spool_dir,
                      spool_asks, spool_gates, spool_prm):
        _ensure_dir(directory)
    ctx["spool_dir"] = spool_dir
    feedback_path = os.path.join(paths["journal_dir"],
                                 "%s.feedback.jsonl" % wave_id)
    ctx["feedback_path"] = feedback_path

    # intake step settlement (only green specs reach this point)
    steps = []
    disposition, ref, _digest = book.settle(
        "intake", "intake", spec_bytes,
        "%s#GREEN" % os.path.basename(spec_path))
    steps.append({"step_id": "intake", "disposition": disposition,
                  "result_ref": ref})

    # slot map: paths and ids only, never file contents (paths-not-contents).
    # wave.budget is rendered/displayed only -- reserved-not-enforced
    # (receipt section 8)
    wave = spec["wave"]
    shared = spec.get("shared")
    slots = {
        "wave.id": wave["id"], "wave.version": wave["version"],
        "wave.budget": str(wave["budget"]), "wave.carrier": wave["carrier"],
        "shared.path": shared or "", "spec.path": _rel(spec_path, engine_dir),
        "spec.name": os.path.basename(spec_path), "spec.sha256": spec_sha,
        "journal.path": _rel(journal_path, engine_dir),
        "spool.path": _rel(spool_dir, engine_dir),
        "receipts.dir": _rel(paths["receipts_dir"], engine_dir),
        "prm.domain": spec["prm"]["domain"],
        "prm.rubric_ver": spec["prm"]["rubric_ver"],
    }

    carrier_module, carrier_provenance = _resolve_carrier(wave["carrier"], ctx)
    ctx["carrier_provenance"] = carrier_provenance

    # stage 4: gates
    for p_index, phase in enumerate(spec["phases"]):
        for gate in phase.get("gates", []):
            step_id = "%d.gate.%s" % (p_index, _safe_name(gate["name"]))
            # capture_stderr is required by the validator but reserved here:
            # both streams are always captured regardless of the flag
            # (reserved-not-enforced, receipt section 8)
            content = _canon({"phase": phase["name"], "name": gate["name"],
                              "cmd": gate["cmd"], "expect_rc": gate["expect_rc"],
                              "capture_stderr": gate["capture_stderr"]})
            settled = book.settled_match(step_id, content)
            if dry_run:
                disposition, ref, _d = book.settle(step_id, "gate", content,
                                                   "%s#DRY-PLAN" % step_id)
                ctx["gate_evidence"].append(
                    {"phase": phase["name"], "name": gate["name"],
                     "rc": -1, "expect_rc": gate["expect_rc"], "match": None,
                     "stdout_path": "", "stderr_path": "",
                     "stdout_bytes": 0, "stderr_bytes": 0, "tail": ""})
                steps.append({"step_id": step_id, "disposition": disposition,
                              "result_ref": ref})
                continue
            if settled is not None:
                # resume: replay the settlement, do not re-pay the subprocess
                tag = settled["result_ref"].split("#", 1)[-1]
                parsed = _parse_gate_tag(tag)
                ctx["gate_evidence"].append(
                    {"phase": phase["name"], "name": gate["name"],
                     "rc": parsed["rc"], "expect_rc": parsed["expect"],
                     "match": parsed["match"],
                     "stdout_path": None, "stderr_path": None,
                     "stdout_bytes": 0, "stderr_bytes": 0,
                     "tail": "", "settled_ref": settled["result_ref"]})
                if parsed["stdout_rel"] and not os.path.isfile(
                        os.path.join(engine_dir, parsed["stdout_rel"])):
                    ctx["missing_spool"].append(parsed["stdout_rel"]
                                                + " (settled row)")
                book.skipped.append({"step_id": step_id, "kind": "gate",
                                     "result_ref": settled["result_ref"],
                                     "content_sha256": settled["content_sha256"]})
                steps.append({"step_id": step_id,
                              "disposition": "skipped-settled",
                              "result_ref": settled["result_ref"]})
                continue
            rc, out_path, err_path, tail = _run_gate(
                gate, phase["name"], spool_gates, gate_timeout,
                os.path.dirname(spec_path))
            match = rc == gate["expect_rc"]
            ref = "%s#RC=%d/EXPECT=%d/%s" % (
                _rel(out_path, engine_dir), rc, gate["expect_rc"],
                "MATCH" if match else "MISMATCH")
            disposition, ref2, _d = book.settle(step_id, "gate", content, ref)
            ctx["gate_evidence"].append(
                {"phase": phase["name"], "name": gate["name"], "rc": rc,
                 "expect_rc": gate["expect_rc"], "match": match,
                 "stdout_path": out_path, "stderr_path": err_path,
                 "stdout_bytes": os.path.getsize(out_path),
                 "stderr_bytes": os.path.getsize(err_path), "tail": tail})
            steps.append({"step_id": step_id, "disposition": disposition,
                          "result_ref": ref2})
            if not match:
                ctx["reds"].append(Red(
                    "RW-E-GATE-RCMISMATCH",
                    "phases[%d].gates[name=%s]" % (p_index, gate["name"]),
                    "gate exited rc=%d but expect_rc=%d; stderr tail: %s"
                    % (rc, gate["expect_rc"], tail or "(empty)")))

    # stage 5: seats (render + carrier dispatch + after_route hook)
    seats_total = 0
    for p_index, phase in enumerate(spec["phases"]):
        for seat in phase.get("seats", []):
            seats_total += 1
            field = "phases[%d].seats[name=%s].ask_template" % (p_index, seat["name"])
            seat_slots = dict(slots)
            seat_slots["seat.name"] = seat["name"]
            seat_slots["phase.name"] = phase["name"]
            # phase.join is rendered into the ask only; no join semantics
            # are enforced (reserved-not-enforced, receipt section 8)
            seat_slots["phase.join"] = phase["join"]
            if seat.get("result_schema_ref"):
                seat_slots["seat.result_schema_ref"] = seat["result_schema_ref"]
            if seat.get("owner_file"):
                seat_slots["seat.owner_file"] = seat["owner_file"]
            try:
                rendered = render_ask(seat["ask_template"], seat_slots, field)
            except _SlotUnknown as exc:
                ctx["reds"].append(Red("RW-C7-ASK-SLOT-UNKNOWN", field,
                                       "ask slot {{%s}} is not in the slot "
                                       "map (slots carry paths and ids only)"
                                       % exc.token))
                continue
            ask_path = os.path.join(
                spool_asks, "%d-%s.md" % (p_index, _safe_name(seat["name"])))
            with open(ask_path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(rendered)
            ask_bytes = rendered.encode("utf-8")
            ask_sha = _sha256_hex(ask_bytes)
            step_id = "%d.seat.%s" % (p_index, _safe_name(seat["name"]))
            content = _canon({"phase": phase["name"], "name": seat["name"],
                              "ask_sha256": ask_sha,
                              "carrier": wave["carrier"]})
            settled = book.settled_match(step_id, content)
            if settled is not None:
                # resume: replay the settlement; the carrier is not consulted
                tag = settled["result_ref"].split("#", 1)[-1]
                ctx["seat_records"].append(
                    {"phase": phase["name"], "name": seat["name"],
                     "disposition": tag or "settled",
                     "note": "settled row replayed; carrier not re-consulted",
                     "ask_path": ask_path, "sha256": ask_sha,
                     "settlement": "skipped-settled",
                     "result_ref": settled["result_ref"]})
                book.skipped.append({"step_id": step_id, "kind": "seat",
                                     "result_ref": settled["result_ref"],
                                     "content_sha256": settled["content_sha256"]})
                steps.append({"step_id": step_id,
                              "disposition": "skipped-settled",
                              "result_ref": settled["result_ref"]})
                continue

            ctx["seat_asks"] = (ctx.get("seat_asks") or []) + [
                {"name": seat["name"], "ask_path": ask_path}]

            entry = {"seat.name": seat["name"], "phase.name": phase["name"],
                     "ask_path": ask_path, "ask_sha256": ask_sha}
            entries_ask = plugins.get("ask_transform") if isinstance(
                plugins.get("ask_transform"), list) else []
            ctx_current = dict(ctx)
            ctx_current.update(entry)
            ctx_current["seats_total"] = seats_total
            ctx_current["seats_skipped"] = sum(
                1 for s in ctx["seat_records"]
                if s["disposition"].lower() == "skipped-honest")
            notes = _run_hooks("ask_transform", entries_ask, ctx_current,
                               os.path.dirname(spec_path),
                               invoke=not dry_run)
            ctx["hooks"].extend(notes)

            if dry_run:
                # planning must not pay carrier side effects either
                disposition_model = {"disposition": "dry-plan", "model_seat": True,
                                     "receipt": None,
                                     "note": "carrier not consulted (dry-run)"}
            else:
                disposition_model = carrier_module.run_seat(entry)
            ref = "%s#%s" % (_rel(ask_path, engine_dir),
                             str(disposition_model.get("disposition", "unknown"))
                             .upper())
            disposition, ref2, _d = book.settle(step_id, "seat", content, ref)
            ctx["seat_records"].append(
                {"phase": phase["name"], "name": seat["name"],
                 "disposition": str(disposition_model.get("disposition", "unknown")),
                 "note": str(disposition_model.get("note", "")),
                 "ask_path": ask_path, "sha256": ask_sha,
                 "settlement": disposition, "result_ref": ref2})
            steps.append({"step_id": step_id, "disposition": disposition,
                          "result_ref": ref2})

    ctx["seats_total"] = seats_total
    ctx["seats_skipped"] = sum(1 for s in ctx["seat_records"]
                               if s["disposition"].lower() == "skipped-honest")
    entries_after = plugins.get("after_route") if isinstance(
        plugins.get("after_route"), list) else []
    ctx["hooks"].extend(_run_hooks("after_route", entries_after, ctx,
                                   os.path.dirname(spec_path),
                                   invoke=not dry_run))

    # stage 5b: mechanical receipts from the spool; the reply-consumption
    # stage entry carries the zeroth-step declaration gate (mount B B-2,
    # the D-7 fix): every seat reply the carrier consumed is checked
    # against the declaration template the intake face stamped on its
    # ask; a violation is a wave red, a warning is a feedback note.
    receipts_found = collect_mechanical_receipts(spool_dir)
    _zeroth_decl_gate(ctx, spool_dir)

    # stage 6: PRM close
    prm = spec["prm"]
    if prm["enabled"] and not dry_run:
        faces = resolve_prm_faces(prm_faces_dir, engine_dir)
        ctx["prm_faces"] = faces
        pack_spec = build_pack_spec(spec, ctx, journal_path)
        pack_spec_path = os.path.join(spool_prm, "pack-spec.json")
        with open(pack_spec_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(pack_spec, ensure_ascii=True, indent=1))
        ledger_path = prm_ledger_path or os.path.join(
            paths["journal_dir"], "%s.prm-ledger.jsonl" % wave_id)

        feedback_rows = []
        calls = [
            ("prm_pack", faces["prm_pack"][0],
             ["--spec", pack_spec_path,
              "--out", os.path.join(spool_prm, "pack.json"),
              "--rubric-ver", prm["rubric_ver"]]),
            ("prm_route", faces["prm_route"][0], []),
            ("prm_ledger", faces["prm_ledger"][0], []),
        ]
        judge_path = os.path.join(spool_prm, "judge-verdict.json")
        route_args = ["--verdict", "INSUFFICIENT", "--grade", "G3",
                      "--confidence", "LOW"]
        if os.path.isfile(judge_path):
            try:
                with open(judge_path, "r", encoding="utf-8") as handle:
                    judge = json.load(handle)
                route_args = ["--verdict", str(judge["verdict"]),
                              "--grade", str(judge["grade"]),
                              "--confidence", str(judge.get("confidence", "MED"))]
            except (ValueError, KeyError) as exc:
                ctx["reds"].append(Red("RW-C7-JUDGE-VERDICT",
                                       "spool/prm/judge-verdict.json",
                                       "judge verdict file unreadable (%s); "
                                       "refusing to guess a verdict"
                                       % _clip(exc)))
                route_args = ["--verdict", "INSUFFICIENT", "--grade", "G3",
                              "--confidence", "LOW"]
        calls[1] = ("prm_route", faces["prm_route"][0],
                    route_args + ["--out", os.path.join(spool_prm, "route.json")])
        ledger_record = {"round": 1, "rubric_ver": prm["rubric_ver"],
                         "domain": prm["domain"], "pilot_n": 0,
                         "metrics": {"gates_total":
                                     float(len(ctx["gate_evidence"])),
                                     "gates_pass": float(sum(
                                         1 for g in ctx["gate_evidence"]
                                         if g["match"])),
                                     "skipped_settled":
                                     float(len(book.skipped)),
                                     "fresh_steps": float(len(book.fresh))},
                         "verdict": "pending", "actor": "rwf-run",
                         "batch": wave_id}
        record_path = os.path.join(spool_prm, "ledger-record.json")
        with open(record_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(ledger_record, ensure_ascii=True))
        calls[2] = ("prm_ledger", faces["prm_ledger"][0],
                    ["--append", record_path, "--ledger", ledger_path])

        for face_name, face_path, argv in calls:
            step_id = "prm.%s" % face_name
            content = _canon({"face": face_name, "argv": argv})
            settled = book.settled_match(step_id, content)
            if settled is not None:
                # resume: replay the settlement; the face is not re-invoked
                tag = settled["result_ref"].split("#", 1)[-1]
                try:
                    rc = int(tag[3:]) if tag.startswith("RC=") else -1
                except ValueError:
                    rc = -1
                ctx["prm_records"].append({"face": face_name, "rc": rc,
                                           "result_ref": settled["result_ref"],
                                           "tail": "(settled row replayed)",
                                           "disposition": "skipped-settled"})
                book.skipped.append({"step_id": step_id, "kind": "prm",
                                     "result_ref": settled["result_ref"],
                                     "content_sha256": settled["content_sha256"]})
                steps.append({"step_id": step_id,
                              "disposition": "skipped-settled",
                              "result_ref": settled["result_ref"]})
                continue
            rc, out_path, tail = _run_prm_face(face_path, argv, spool_prm,
                                               engine_dir)
            ref = "%s#RC=%d" % (_rel(out_path, engine_dir), rc)
            disposition, ref2, _d = book.settle(step_id, "prm", content, ref)
            ctx["prm_records"].append({"face": face_name, "rc": rc,
                                       "result_ref": ref2, "tail": _clip(tail, 160),
                                       "disposition": disposition})
            steps.append({"step_id": step_id, "disposition": disposition,
                          "result_ref": ref2})
            if rc != 0:
                ctx["reds"].append(Red("RW-E-PRM-FACE-RC", "prm.%s" % face_name,
                                       "face exited rc=%d; output tail: %s"
                                       % (rc, _clip(tail, 120))))
                feedback_rows.append(_feedback_row(
                    face_name, prm["rubric_ver"], "broken",
                    "%s call failed with rc=%d" % (face_name, rc),
                    "cmd: %s ; rc=%d ; stderr: %s"
                    % (_clip(" ".join([sys.executable, "-I", face_path] + argv), 90),
                       rc, _clip(tail, 120)),
                    "see face output tail in %s" % _rel(out_path, engine_dir),
                    wave_id))
            else:
                feedback_rows.append(_feedback_row(
                    face_name, prm["rubric_ver"], "worked",
                    "%s call settled green (rc=0)" % face_name,
                    "cmd: %s ; rc=0"
                    % _clip(" ".join([sys.executable, "-I", face_path] + argv), 110),
                    "", wave_id))
        entries_sink = plugins.get("feedback_sink") if isinstance(
            plugins.get("feedback_sink"), list) else []
        ctx["feedback_rows"] = feedback_rows
        if entries_sink:
            ctx["hooks"].extend(_run_hooks("feedback_sink", entries_sink, ctx,
                                           os.path.dirname(spec_path),
                                           invoke=not dry_run))
        else:
            # the feedback law is not optional: with no registered sink the
            # built-in JSONL sink takes the slot (registry first, fallback)
            outcome = _builtin_feedback_jsonl(ctx)
            ctx["hooks"].append({"slot": "feedback_sink",
                                 "entry": "feedback-jsonl",
                                 "provenance": "builtin-fallback (empty slot)",
                                 "verdict": outcome["verdict"],
                                 "note": outcome["note"]})
        for note in ctx["hooks"]:
            if note["slot"] == "feedback_sink":
                ctx["feedback_notes"].append(note["note"])
    elif prm["enabled"] and dry_run:
        ctx["prm_faces"] = resolve_prm_faces(prm_faces_dir, engine_dir)

    # stage 7: receipt (adjudicated, then written)
    verdict = "RED" if ctx["reds"] else ("PLAN" if dry_run else "GREEN")
    receipt_text = build_receipt(spec, ctx, book, receipts_found,
                                 ctx["hooks"], verdict)
    entries_adj = plugins.get("receipt_adjudicator") if isinstance(
        plugins.get("receipt_adjudicator"), list) else []
    ctx_adj = dict(ctx)
    ctx_adj["receipt_text"] = receipt_text
    ctx["hooks"].extend(_run_hooks("receipt_adjudicator", entries_adj, ctx_adj,
                                   os.path.dirname(spec_path),
                                   invoke=not dry_run))
    if ctx["reds"]:
        verdict = "RED"
        receipt_text = build_receipt(spec, ctx, book, receipts_found,
                                     ctx["hooks"], verdict)
    receipt_path = _write_receipt(paths["receipts_dir"], wave_id, receipt_text)
    if not dry_run:
        content = receipt_text.encode("utf-8")
        disposition, ref, _d = book.settle(
            "receipt", "receipt", content,
            "%s#SECTIONS=8/%s" % (_rel(receipt_path, engine_dir), verdict))
        steps.append({"step_id": "receipt", "disposition": disposition,
                      "result_ref": ref})
    else:
        steps.append({"step_id": "receipt", "disposition": "dry-plan",
                      "result_ref": "%s#DRY-PLAN" % _rel(receipt_path, engine_dir)})

    return {"rc": RC_RED if ctx["reds"] else RC_GREEN, "verdict": verdict,
            "wave_id": wave_id, "journal_path": journal_path,
            "receipt_path": receipt_path, "steps": steps,
            "counts": book.counts(), "reds": [r.line() for r in ctx["reds"]],
            "gates": ctx["gate_evidence"], "seats": ctx["seat_records"],
            "prm": ctx["prm_records"], "receipt_sha256":
                _sha256_hex(receipt_text.encode("utf-8"))}


# --------------------------------------------------------------------------
# selftest (rc0 iff every vector passes)
# --------------------------------------------------------------------------

def _selftest_spec(tmp, **overrides):
    """A minimal valid rwf-wave/1 spec for the vector group."""
    gate_cmd = [sys.executable, "-I", "-c", "print('gate-ok')"]
    spec = {
        "wave": {"id": "vec-wave", "version": "1.0.0", "budget": 30,
                 "carrier": "builtin.std"},
        "shared": None,
        "phases": [
            {"name": "Check", "join": "all",
             "seats": [{"name": "watcher",
                        "ask_template": "Read {{spec.path}} and the journal "
                                        "{{journal.path}}; report at "
                                        "{{spool.path}}."}],
             "gates": [{"name": "always-green", "cmd": gate_cmd,
                        "expect_rc": 0, "capture_stderr": True}]},
            {"name": "Report", "join": "seq",
             "seats": [{"name": "scribe",
                        "ask_template": "Summarize wave {{wave.id}} for "
                                        "{{prm.domain}}."}],
             "gates": []},
        ],
        "plugins": {"before_intake": [], "after_route": ["route-logger"],
                    "ask_transform": [], "receipt_adjudicator": ["receipt-face"],
                    "feedback_sink": []},
        "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                "domain": "vec-domain"},
        "holes": [],
    }
    for path, value in overrides.items():
        keys = path.split(".")
        target = spec
        for key in keys[:-1]:
            target = target[int(key)] if key.isdigit() else target[key]
        last = keys[-1]
        if last.isdigit():
            target[int(last)] = value
        else:
            target[last] = value
    spec_path = os.path.join(tmp, "spec.json")
    with open(spec_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(spec, ensure_ascii=True, indent=1))
    return spec_path


def _selftest_engine(tmp):
    """A temp engine tree carrying the built-in carrier module."""
    engine_dir = os.path.join(tmp, "engine")
    carriers = os.path.join(engine_dir, "carriers")
    os.makedirs(carriers, exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "carriers", "dry_run.py"),
                os.path.join(carriers, "dry_run.py"))
    return engine_dir


STUB_PACK = (
    "import argparse, json, sys\n"
    "p = argparse.ArgumentParser()\n"
    "p.add_argument('--spec')\n"
    "p.add_argument('--out')\n"
    "p.add_argument('--rubric-ver')\n"
    "a = p.parse_args()\n"
    "spec = {}\n"
    "if a.spec:\n"
    "    with open(a.spec) as h:\n"
    "        spec = json.load(h)\n"
    "if a.out:\n"
    "    with open(a.out, 'w') as h:\n"
    "        json.dump({'schema': 'stub-pack/1', 'rubric_ver': a.rubric_ver,\n"
    "                   'spec_top_keys': sorted(spec.keys())}, h)\n"
    "print('stub-pack ok')\n"
    "sys.exit(0)\n")

STUB_ROUTE = (
    "import argparse, json, sys\n"
    "p = argparse.ArgumentParser()\n"
    "p.add_argument('--verdict')\n"
    "p.add_argument('--grade')\n"
    "p.add_argument('--confidence')\n"
    "p.add_argument('--out')\n"
    "a = p.parse_args()\n"
    "line = {'schema': 'stub-route/1', 'verdict': a.verdict,\n"
    "        'grade': a.grade, 'confidence': a.confidence}\n"
    "print(json.dumps(line))\n"
    "if a.out:\n"
    "    with open(a.out, 'w') as h:\n"
    "        json.dump(line, h)\n"
    "sys.exit(0)\n")

STUB_LEDGER = (
    "import argparse, json, sys\n"
    "p = argparse.ArgumentParser()\n"
    "p.add_argument('--append')\n"
    "p.add_argument('--ledger')\n"
    "p.add_argument('--read', action='store_true')\n"
    "a = p.parse_args()\n"
    "if a.append and a.ledger:\n"
    "    with open(a.append) as h:\n"
    "        rec = json.load(h)\n"
    "    with open(a.ledger, 'a') as h:\n"
    "        h.write(json.dumps(rec) + chr(10))\n"
    "print('stub-ledger ok')\n"
    "sys.exit(0)\n")


def _stub_faces(tmp):
    faces = os.path.join(tmp, "faces")
    os.makedirs(faces, exist_ok=True)
    for name, body in (("prm_pack.py", STUB_PACK), ("prm_route.py", STUB_ROUTE),
                       ("prm_ledger.py", STUB_LEDGER)):
        with open(os.path.join(faces, name), "w", encoding="ascii") as handle:
            handle.write(body)
    return faces


def _red_hook_plugin(tmp):
    """A script-path plugin whose HOOK returns red (fail-loud named)."""
    path = os.path.join(tmp, "red_adjudicator.py")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("def HOOK(ctx):\n"
                     "    return {'verdict': 'red',\n"
                     "            'note': 'adjudicator refuses this receipt'}\n")
    return path


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def run_selftest():
    """Runner-stage vectors (v01-v15) plus the mount-B declaration-gate
    vectors (z1-z3); rc0 iff all pass."""
    results = []
    py = sys.executable

    # v01 dry-run plan: nothing executed, nothing appended, PLAN receipt
    tmp = tempfile.mkdtemp(prefix="rwf_run_v01_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        summary = run_wave(spec_path, engine_dir=engine, dry_run=True)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        with open(summary["receipt_path"], "r", encoding="utf-8") as handle:
            headings = [ln.strip() for ln in handle if SECTION_RE.match(ln.strip())]
        ok = (summary["rc"] == RC_GREEN and summary["verdict"] == "PLAN"
              and not os.path.exists(journal)
              and headings == list(RECEIPT_SECTIONS)
              and summary["counts"]["rows_appended"] == 0)
        results.append(_report("v01", "dry-run plans, executes and appends "
                               "nothing", ok,
                               "rc0 PLAN, no journal, 8 sections",
                               [summary["verdict"],
                                "journal_exists=%s" % os.path.exists(journal),
                                "headings=%d" % len(headings)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v02 fresh real run: gate executed, volume settled, GREEN; journal
    # bytes LF-only; receipt section 8 carries the reserved-fields table
    tmp = tempfile.mkdtemp(prefix="rwf_run_v02_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        summary = run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        rows = journal_read(journal)
        gate = summary["gates"][0]
        with open(journal, "rb") as handle:
            journal_bytes = handle.read()
        with open(summary["receipt_path"], "r", encoding="utf-8") as handle:
            receipt_text = handle.read()
        reserved_ok = ("reserved-not-enforced" in receipt_text
                       and "wave.budget" in receipt_text
                       and "phases[*].join" in receipt_text
                       and "gates[*].capture_stderr" in receipt_text
                       and "holes[*]" in receipt_text)
        ok = (summary["rc"] == RC_GREEN and summary["verdict"] == "GREEN"
              and len(rows) == 5  # intake + gate + two seats + receipt
              and gate["rc"] == 0 and gate["match"]
              and os.path.isfile(gate["stdout_path"])
              and os.path.isfile(gate["stderr_path"])
              and b"\r" not in journal_bytes  # JSONL rows stay LF-terminated
              and reserved_ok)
        results.append(_report("v02", "fresh run settles the volume green "
                               "(LF-only journal, section 8 reserved table)",
                               ok, "rc0 GREEN, 5 rows, both streams on disk",
                               ["rc=%d verdict=%s rows=%d reserved=%s"
                                % (summary["rc"], summary["verdict"],
                                   len(rows), reserved_ok)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v03 resume: everything replayed but the per-run receipt
    tmp = tempfile.mkdtemp(prefix="rwf_run_v03_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        gate_row = [r for r in journal_read(journal)
                    if r["step_id"] == "0.gate.always-green"][-1]
        before = len(journal_read(journal))
        second = run_wave(spec_path, engine_dir=engine, journal_path=journal)
        after = len(journal_read(journal))
        gate = second["gates"][0]
        ok = (second["rc"] == RC_GREEN
              and second["counts"]["skipped_settled"] == 4
              and second["counts"]["fresh_steps"] == 1  # per-run receipt
              and after == before + 1
              and gate["stdout_path"] is None
              and gate["settled_ref"] == gate_row["result_ref"])
        results.append(_report("v03", "resume replays settled steps without "
                               "re-paying them", ok,
                               "4 skipped, 1 fresh (receipt), rows+1",
                               ["skipped=%d fresh=%d rows %d->%d"
                                % (second["counts"]["skipped_settled"],
                                   second["counts"]["fresh_steps"],
                                   before, after)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v04 gate mismatch: separate stream capture isolates the failing stream
    tmp = tempfile.mkdtemp(prefix="rwf_run_v04_")
    try:
        engine = _selftest_engine(tmp)
        cmd = [py, "-I", "-c",
               "import sys; sys.stdout.write('fine'); "
               "sys.stderr.write('the real fault'); sys.exit(3)"]
        spec_path = _selftest_spec(
            tmp, **{"phases.0.gates.0.cmd": cmd})
        summary = run_wave(spec_path, engine_dir=engine)
        gate = summary["gates"][0]
        with open(gate["stdout_path"], "rb") as handle:
            out_bytes = handle.read()
        with open(gate["stderr_path"], "rb") as handle:
            err_bytes = handle.read()
        ok = (summary["rc"] == RC_RED and summary["verdict"] == "RED"
              and any(r.startswith("RED RW-E-GATE-RCMISMATCH")
                      for r in summary["reds"])
              and out_bytes == b"fine" and b"the real fault" in err_bytes)
        results.append(_report("v04", "rc mismatch is a named wave red with "
                               "both streams captured separately", ok,
                               "rc1 RED, stdout clean, stderr holds the fault",
                               summary["reds"] or ["no reds"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v05 spec rejected at intake: fail-loud fault carrying the red lines
    tmp = tempfile.mkdtemp(prefix="rwf_run_v05_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        with open(spec_path, "r", encoding="utf-8") as handle:
            spec_obj = json.load(handle)
        spec_obj["phases"][1]["seats"][0]["name"] = "watcher"
        with open(spec_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(spec_obj, ensure_ascii=True, indent=1))
        rejected = False
        reds = []
        try:
            run_wave(spec_path, engine_dir=engine)
        except SpecRejected as exc:
            rejected = True
            reds = [r.line() for r in exc.reds]
        ok = rejected and any("PH-E-SEAT-DUP" in ln for ln in reds)
        results.append(_report("v05", "red spec fails loud at intake", ok,
                               "SpecRejected with PH-E-SEAT-DUP",
                               reds[:2]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v06 resume after content change: changed step runs fresh, rest replay
    tmp = tempfile.mkdtemp(prefix="rwf_run_v06_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        run_wave(spec_path, engine_dir=engine)
        with open(spec_path, "r", encoding="utf-8") as handle:
            spec_obj = json.load(handle)
        spec_obj["phases"][0]["gates"][0]["cmd"] = [
            py, "-I", "-c", "print('gate-v2')"]
        with open(spec_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(spec_obj, ensure_ascii=True, indent=1))
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        second = run_wave(spec_path, engine_dir=engine, journal_path=journal)
        ok = (second["rc"] == RC_GREEN
              and second["counts"]["fresh_steps"] == 3  # intake + gate + receipt
              and second["counts"]["skipped_settled"] == 2
              and second["gates"][0]["stdout_path"] is not None)
        results.append(_report("v06", "changed gate content re-runs, the "
                               "untouched seats replay", ok,
                               "3 fresh (intake/gate/receipt), 2 skipped",
                               ["fresh=%d skipped=%d"
                                % (second["counts"]["fresh_steps"],
                                   second["counts"]["skipped_settled"])]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v07 PRM close with stub faces: pack, route, ledger, feedback rows
    tmp = tempfile.mkdtemp(prefix="rwf_run_v07_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(
            tmp, **{"prm": {"enabled": True, "rubric_ver": "R-PRM-1.3",
                            "domain": "vec-domain"}})
        faces = _stub_faces(tmp)
        summary = run_wave(spec_path, engine_dir=engine, prm_faces_dir=faces)
        feedback = os.path.join(engine, "journal", "vec-wave.feedback.jsonl")
        rows = []
        if os.path.isfile(feedback):
            with open(feedback, "r", encoding="utf-8") as handle:
                rows = [json.loads(ln) for ln in handle if ln.strip()]
        shapes = all(set(r.keys()) == set(FEEDBACK_KEYS) and r["kind"] ==
                     "worked" for r in rows)
        ledger = os.path.join(engine, "journal", "vec-wave.prm-ledger.jsonl")
        route_rc = [rec for rec in summary["prm"] if rec["face"] == "prm_route"]
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        with open(feedback, "rb") as handle:
            feedback_bytes = handle.read()
        with open(journal, "rb") as handle:
            journal_bytes = handle.read()
        lf_ok = b"\r" not in feedback_bytes and b"\r" not in journal_bytes
        ok = (summary["rc"] == RC_GREEN and len(rows) == 3 and shapes
              and os.path.isfile(ledger)
              and len(summary["prm"]) == 3
              and all(rec["rc"] == 0 for rec in summary["prm"])
              and lf_ok)
        results.append(_report("v07", "PRM close packs, routes, ledgers and "
                               "lands nine-field LF-only feedback rows", ok,
                               "rc0, 3 worked rows, ledger written",
                               ["feedback=%d ledger=%s route_rc=%s lf=%s"
                                % (len(rows), os.path.isfile(ledger),
                                   route_rc[0]["rc"] if route_rc else "?",
                                   lf_ok)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v08 PRM enabled without faces: honest fail-loud, no fabricated skip
    tmp = tempfile.mkdtemp(prefix="rwf_run_v08_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(
            tmp, **{"prm": {"enabled": True, "rubric_ver": "R-PRM-1.3",
                            "domain": "vec-domain"}})
        code = "no-fault"
        try:
            run_wave(spec_path, engine_dir=engine)
        except Fault as fault:
            code = fault.code
        ok = code == "RW-C7-PRM-FACE-UNRESOLVED"
        results.append(_report("v08", "enabled PRM without resolvable faces "
                               "fails loud", ok, "RW-C7-PRM-FACE-UNRESOLVED",
                               [code]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v09 unknown ask slot: named wave red, planning aborts cleanly
    tmp = tempfile.mkdtemp(prefix="rwf_run_v09_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(
            tmp, **{"phases.0.seats.0.ask_template": "Open {{ghost.token}} now."})
        summary = run_wave(spec_path, engine_dir=engine)
        ok = (summary["rc"] == RC_RED
              and any("RW-C7-ASK-SLOT-UNKNOWN" in r for r in summary["reds"]))
        results.append(_report("v09", "unknown ask slot is a named red", ok,
                               "rc1 with RW-C7-ASK-SLOT-UNKNOWN",
                               summary["reds"] or ["no reds"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v10 script-path adjudicator returning red: wave red, plugin named
    tmp = tempfile.mkdtemp(prefix="rwf_run_v10_")
    try:
        engine = _selftest_engine(tmp)
        red_path = _red_hook_plugin(tmp)
        spec_path = _selftest_spec(
            tmp, **{"plugins.receipt_adjudicator": [red_path]})
        summary = run_wave(spec_path, engine_dir=engine)
        ok = (summary["rc"] == RC_RED
              and any("RW-C7-HOOK-RED" in r and "red_adjudicator" in r
                      for r in summary["reds"]))
        results.append(_report("v10", "red plugin verdict is a named wave "
                               "red", ok, "rc1 with RW-C7-HOOK-RED",
                               summary["reds"] or ["no reds"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v11 journal contract violation: named fault, no silent tolerance
    tmp = tempfile.mkdtemp(prefix="rwf_run_v11_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        with open(journal, "a", encoding="utf-8") as handle:
            handle.write("{\"step_id\": \"x\"}\n")
        code = "no-fault"
        try:
            run_wave(spec_path, engine_dir=engine, journal_path=journal)
        except Fault as fault:
            code = fault.code
        ok = code == "RW-C7-JOURNAL-ROW"
        results.append(_report("v11", "journal row violating the five-key "
                               "contract is a fault", ok,
                               "RW-C7-JOURNAL-ROW", [code]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v12 dry-run twice: still zero rows; carrier never consulted in a plan
    tmp = tempfile.mkdtemp(prefix="rwf_run_v12_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        run_wave(spec_path, engine_dir=engine, dry_run=True)
        second = run_wave(spec_path, engine_dir=engine, dry_run=True)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        seat = second["seats"][0]
        ok = (not os.path.exists(journal) and second["verdict"] == "PLAN"
              and seat["disposition"] == "dry-plan")
        results.append(_report("v12", "repeated dry-runs stay side-effect "
                               "free on the volume", ok,
                               "PLAN, no journal, seats dry-plan",
                               [second["verdict"],
                                "journal=%s" % os.path.exists(journal)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v13 gate subprocess cwd: the spec file's directory (explicit param,
    # replacing the never-written _spec_path gate key)
    tmp = tempfile.mkdtemp(prefix="rwf_run_v13_")
    try:
        engine = _selftest_engine(tmp)
        cmd = [py, "-I", "-c", "import os; print(os.getcwd())"]
        spec_path = _selftest_spec(tmp, **{"phases.0.gates.0.cmd": cmd})
        summary = run_wave(spec_path, engine_dir=engine)
        gate = summary["gates"][0]
        with open(gate["stdout_path"], "rb") as handle:
            reported = handle.read().decode("utf-8", "replace").strip()
        want = os.path.dirname(os.path.abspath(spec_path))
        ok = (gate["rc"] == 0 and gate["match"]
              and os.path.realpath(reported) == os.path.realpath(want))
        results.append(_report("v13", "gate subprocess runs with cwd = the "
                               "spec file's directory", ok,
                               "cwd == spec dir",
                               [reported or "(no stdout)"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v14 journal tail truncation (unit): strict read faults; recovered
    # read quarantines the half-line byte-exact and resumes on intact rows
    tmp = tempfile.mkdtemp(prefix="rwf_run_v14_")
    try:
        journal = os.path.join(tmp, "j.jsonl")
        rows_ok = [
            {"step_id": "a", "kind": "intake", "content_sha256": "0" * 64,
             "result_ref": "a#GREEN", "ts_kind": TS_KIND},
            {"step_id": "b", "kind": "gate", "content_sha256": "1" * 64,
             "result_ref": "b#RC=0/EXPECT=0/MATCH", "ts_kind": TS_KIND},
        ]
        with open(journal, "w", encoding="utf-8", newline="\n") as handle:
            for row in rows_ok:
                handle.write(json.dumps(row, ensure_ascii=True) + "\n")
        with open(journal, "a", encoding="utf-8", newline="") as handle:
            handle.write('{"step_id": "c", "kind": "se')
        strict_code = "no-fault"
        try:
            journal_read(journal)
        except Fault as fault:
            strict_code = fault.code
        events = []
        rows = journal_read(journal, recovery=events, recover_tail=True)
        sidecar = journal + ".truncated"
        with open(sidecar, "rb") as handle:
            sidecar_bytes = handle.read()
        with open(journal, "rb") as handle:
            journal_bytes = handle.read()
        events2 = []
        rows2 = journal_read(journal, recovery=events2, recover_tail=True)
        ok = (strict_code == "RW-C7-JOURNAL-ROW"
              and len(rows) == 2 and len(events) == 1
              and events[0]["line"] == 3
              and sidecar_bytes.endswith(b'{"step_id": "c", "kind": "se\n')
              and b'"kind": "se' not in journal_bytes
              and b'"step_id": "a"' in journal_bytes
              and len(rows2) == 2 and len(events2) == 0)
        results.append(_report("v14", "truncated tail: strict read faults; "
                               "recovered read quarantines the half-line and "
                               "keeps the intact rows (idempotent)", ok,
                               "fault strict; 2 rows + 1 event + sidecar",
                               ["strict=%s events=%d rows=%d events2=%d"
                                % (strict_code, len(events), len(rows),
                                   len(events2))]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # v15 journal tail truncation (end to end): named red, run continues
    # with a receipt, next resume run is green again
    tmp = tempfile.mkdtemp(prefix="rwf_run_v15_")
    try:
        engine = _selftest_engine(tmp)
        spec_path = _selftest_spec(tmp)
        first = run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "vec-wave.jsonl")
        with open(journal, "a", encoding="utf-8", newline="") as handle:
            handle.write('{"step_id": "receipt", "content_sha256": "ab')
        second = run_wave(spec_path, engine_dir=engine, journal_path=journal)
        sidecar = journal + ".truncated"
        tail_red = any(r.startswith("RED RW-C7-JOURNAL-TAIL-TRUNCATED")
                       for r in second["reds"])
        with open(journal, "rb") as handle:
            journal_bytes = handle.read()
        third = run_wave(spec_path, engine_dir=engine, journal_path=journal)
        ok = (first["rc"] == RC_GREEN
              and second["verdict"] == "RED" and tail_red
              and os.path.isfile(sidecar)
              and b'"content_sha256": "ab' not in journal_bytes
              and os.path.isfile(second["receipt_path"])
              and third["rc"] == RC_GREEN
              and not any("JOURNAL-TAIL-TRUNCATED" in r
                          for r in third["reds"]))
        results.append(_report("v15", "truncated journal tail: named red, "
                               "quarantined to .truncated, resume continues, "
                               "next run green", ok,
                               "rc1 RED named, sidecar written, then rc0",
                               second["reds"][:2] or ["no reds"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- mount B B-2 vectors z1..z3 (wave RW-UPG8-20261225): the
    # zeroth-step declaration gate at the reply-consumption stage entry.
    tmp = tempfile.mkdtemp(prefix="rwf_run_zgate_")
    saved_decl_env = os.environ.pop(ZEROTH_DECL_ENV, None)
    saved_skills_env = os.environ.pop(ZEROTH_DECL_SKILLS_DIR_ENV, None)
    try:
        spool = os.path.join(tmp, "spool")
        results_dir = os.path.join(spool, "results")
        os.makedirs(results_dir)
        legal_decl = (
            "zeroth step: skills loaded + cards read\n"
            "skillsLoaded:\n"
            "- cw-ci-sop: loaded\n"
            "cardsRead:\n"
            "- D:/fixture/cards/ci-card.md\n"
            "standards: criteria adopted\n")

        def _typed(seat, standards):
            with open(os.path.join(results_dir, "%s.receipt.json" % seat),
                      "w", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps({"schema": "zcode-seat-result/2",
                                         "seat": seat, "wave_id": "w",
                                         "state": "PASS",
                                         "evidence": "ran",
                                         "standards": standards,
                                         "packet": "p.json",
                                         "packet_sha256": "0" * 64,
                                         "ask_sha256": "1" * 64},
                                        ensure_ascii=True) + "\n")

        def _gate_ctx(records):
            return {"engine_dir": os.path.dirname(
                        os.path.abspath(__file__)),
                    "seat_records": records, "reds": [],
                    "feedback_notes": []}

        # z1 a consumed seat with a legal declaration passes clean; a
        # consumed seat with an absent declaration is a named red.
        _typed("good-seat", legal_decl)
        ctx1 = _gate_ctx([{"name": "good-seat",
                           "disposition": "executed"}])
        _zeroth_decl_gate(ctx1, spool)
        # z2 the absent-declaration and no-typed-result refusals.
        _typed("mute-seat", "")
        ctx2 = _gate_ctx([{"name": "mute-seat",
                           "disposition": "executed"},
                          {"name": "ghost-seat",
                           "disposition": "executed"}])
        _zeroth_decl_gate(ctx2, spool)
        ok_z = (not ctx1["reds"]
                and len(ctx2["reds"]) == 2
                and all(r.code == "RW-C7-SEAT-ZEROTH-DECL"
                        for r in ctx2["reds"]))
        results.append(_report(
            "z1+z2", "declaration gate: legal reply clean; absent "
            "declaration and missing typed result are named reds", ok_z,
            "0 reds for the legal reply; 2 RW-C7-SEAT-ZEROTH-DECL reds",
            [str(len(ctx1["reds"])), str(len(ctx2["reds"])),
             str([r.code for r in ctx2["reds"]])]))

        # z3 the off-switch env and the untouched dry-run shape: skip
        # dispositions are never checked, and ENFORCE=0 disables the gate
        # entirely (a phantom seat passes silently by the declared off
        # switch, loud note in feedback_notes).
        os.environ[ZEROTH_DECL_ENV] = "0"
        ctx3 = _gate_ctx([{"name": "ghost-seat",
                           "disposition": "executed"}])
        _zeroth_decl_gate(ctx3, spool)
        os.environ.pop(ZEROTH_DECL_ENV, None)
        ctx4 = _gate_ctx([{"name": "skipped-seat",
                           "disposition": "skipped-honest"}])
        _zeroth_decl_gate(ctx4, spool)
        ok_z3 = (not ctx3["reds"]
                 and any("disabled" in n for n in ctx3["feedback_notes"])
                 and not ctx4["reds"]
                 and not ctx4["feedback_notes"])
        results.append(_report(
            "z3", "off-switch env disables the gate; skipped-honest "
            "seats are never checked", ok_z3,
            "0 reds with the off-switch (named note); skipped seat "
            "untouched",
            [str(len(ctx3["reds"])), str(ctx3["feedback_notes"][:1]),
             str(len(ctx4["reds"]))]))
    finally:
        if saved_decl_env is not None:
            os.environ[ZEROTH_DECL_ENV] = saved_decl_env
        if saved_skills_env is not None:
            os.environ[ZEROTH_DECL_SKILLS_DIR_ENV] = saved_skills_env
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _cmd_run(args):
    try:
        summary = run_wave(args.spec, engine_dir=args.engine_dir,
                           journal_path=args.resume, dry_run=args.dry_run,
                           gate_timeout=args.gate_timeout,
                           prm_faces_dir=args.prm_faces,
                           prm_ledger_path=args.prm_ledger)
    except SpecRejected as exc:
        for red in exc.reds:
            print(red.line())
        sys.stderr.write("FAULT %s field=spec :: spec rejected at intake by "
                         "rwf_spec (%d red line(s) above); the wave cannot "
                         "start\n" % ("RW-C7-SPEC-REJECTED", len(exc.reds)))
        return RC_FAULT
    except Fault as fault:
        sys.stderr.write(fault.line() + "\n")
        return RC_FAULT
    for red in summary["reds"]:
        print(red)
    counts = summary["counts"]
    print("RUN wave=%s verdict=%s settled_rows=%d skipped_settled=%d "
          "fresh=%d appended=%d gates=%d/%d receipt=%s"
          % (summary["wave_id"], summary["verdict"], counts["settled_rows"],
             counts["skipped_settled"], counts["fresh_steps"],
             counts["rows_appended"],
             sum(1 for g in summary["gates"] if g.get("match")),
             len(summary["gates"]), summary["receipt_path"]))
    return summary["rc"]


def _cmd_selftest(_args):
    return run_selftest()


def _cmd_battery_selftest():
    """--selftest: built-in vectors plus the frozen battery under selftest/."""
    rc_vectors = run_selftest()
    battery_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "selftest", "battery.py")
    battery = _load_module("rwf_selftest_battery", battery_path)
    rc_battery = battery.run_battery()
    if rc_vectors == RC_GREEN and rc_battery == RC_GREEN:
        return RC_GREEN
    return rc_battery if rc_battery != RC_GREEN else rc_vectors


def main(argv=None):
    tokens = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="rwf-wave/1 wave runner (pure stdlib; stages: intake, "
                    "journal, resume, gates, seats, prm close, receipt, "
                    "hooks)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the built-in selftest vectors and then the "
                             "frozen battery under engine/selftest; rc0 iff "
                             "every vector passes")
    sub = parser.add_subparsers(dest="command")
    sub.required = "--selftest" not in tokens
    p_run = sub.add_parser("run", help="run one wave spec")
    p_run.add_argument("--spec", required=True, help="path to the wave spec "
                       "JSON file")
    p_run.add_argument("--resume", default=None,
                       help="append-only journal JSONL to replay (default: "
                            "<engine-dir>/journal/<wave-id>.jsonl)")
    p_run.add_argument("--dry-run", action="store_true",
                       help="plan and hash everything; execute nothing; "
                            "append nothing")
    p_run.add_argument("--engine-dir", default=None,
                       help="engine tree root (default: this file's "
                            "directory)")
    p_run.add_argument("--gate-timeout", type=int, default=600,
                       help="per-gate subprocess cap in seconds (default 600)")
    p_run.add_argument("--prm-faces", default=None,
                       help="directory holding prm_pack.py / prm_route.py / "
                            "prm_ledger.py (or plugins/prm_faces.json registry)")
    p_run.add_argument("--prm-ledger", default=None,
                       help="calibration ledger path override (default: "
                            "<engine-dir>/journal/<wave-id>.prm-ledger.jsonl)")
    p_run.set_defaults(func=_cmd_run)
    p_self = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector passes")
    p_self.set_defaults(func=_cmd_selftest)
    args = parser.parse_args(tokens)
    if args.selftest:
        return _cmd_battery_selftest()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
