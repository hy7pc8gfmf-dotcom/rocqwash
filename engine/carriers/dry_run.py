#!/usr/bin/env python3
# -*- coding: ascii -*-
"""carrier face: dry_run -- the no-model carrier (engine face: carriers.dry_run).

Carrier contract (the openness interface)
-----------------------------------------
A carrier face serves a wave's seats without the runner knowing anything
about how.  This module carries BOTH binding surfaces:

  1. The carrier contract every third-party carrier implements:

         load(context)    -> dispatch packets   (list of dicts, pure)
         collect(context) -> receipts           (list of dicts)

     ``load`` is the plan: one dispatch packet per seat, nothing written.
     ``collect`` is the sweep: model seats are marked SKIPPED-honest on the
     spool, mechanical receipts are read from the spool, and the receipt
     record list is returned.  A THIRD carrier (for example a ZCode-host
     adapter) implements these two functions and is added by dropping one
     file in engine/carriers/ and naming it from the wave spec -- the runner
     is never touched.  engine/carriers/README.md is the master copy of the
     openness contract.

  2. The runner binding consumed by rwf_run._resolve_carrier (registered
     plugin first: engine/plugins/carrier.py; built-in fallback: this file):

         CARRIER_NAMES          tuple of face names served
         run_seat(entry)        -> one disposition dict per seat:
                {"disposition": str, "model_seat": bool,
                 "receipt": path or None, "note": str}

     ``entry`` carries {"seat.name", "phase.name", "ask_path", "ask_sha256"};
     the spool dir is derived from ask_path (the runner stages rendered asks
     under <spool>/asks/).  run_seat never raises: a malformed entry is
     settled skipped-honest with the complaint in ``note``.

What the no-model face does
---------------------------
It executes nothing: no model call, no network, no subprocess (subprocess
belongs to the gate execution site of the runner, the same boundary the spec
face states for itself).

  - model seats are marked SKIPPED-honest on the spool: one receipt packet
    per model seat that has no packet yet, state "SKIPPED-honest", reason in
    ``evidence``.  A seat that already carries a packet is reported as
    found, never overwritten, never fabricated;
  - mechanical receipts are read from the spool, never invented.  This face
    never runs a gate command; it reads whatever packets have landed.

Spool contract (shared by every writer and reader)
--------------------------------------------------
The spool dir is ``engine/spool/<wave-id>/`` by default (resolved from this
file's own location), or the ``spool_dir`` given in the context.  Packets
live at the spool TOP LEVEL: each ``*.json`` file there is ONE seat receipt
packet (subdirectories ``asks/``, ``gates/``, ``prm/`` belong to the runner
and are not swept by this face; ``.md`` ask files and ``.jsonl`` ledger
files never parse as packets):

    {"seat": <non-empty str>, "state": <non-empty str>, "evidence": <non-empty str>}

Exact key set; unknown and missing keys are both red.  ``state`` must be in
the registry below.  Packet file names must be ASCII (engine discipline:
ASCII filenames).

    state registry: "PASS" | "FAIL" | "SKIPPED-honest"

Two packet name families keep the buckets apart:

    *.receipt.json        mechanical receipts dropped by gate sites (the
                          runner harvests this family, paths only)
    skip-<seat>-<sha12>.json   honest-skip packets written by this face

Skip marking (idempotent by content)
------------------------------------
Packet bytes are canonical JSON (sorted keys, ASCII, tight separators).  The
skip file name is content addressed: ``skip-<seat>-<sha12>.json``.  If a
packet with the same canonical content exists anywhere on the spool, or the
content-addressed file exists with the same bytes, nothing is written.  A
file already at the target name with different bytes is red
PH-C9-RECEIPT-CONFLICT and is never overwritten.

Context contract (strict shape)
-------------------------------
    {
      "wave_id":      non-empty string, grammar ^[a-z0-9][a-z0-9._-]*$
                      (the grammar the spec face enforces on wave.id),
      "wave_version": non-empty string,
      "shared":       non-empty path string or null,
      "seats":        [ seat... ]  (possibly empty),
      "spool_dir":    optional non-empty path string
    }
    seat = {"name":  non-empty string, grammar ^[A-Za-z0-9][A-Za-z0-9._-]*$
                    (packet file names derive from it; the carrier face is
                     stricter than the spec face, which only asks for a
                     non-empty string),
            "kind":  "model" | "mechanical"  (optional; missing = "model"),
            "phase": optional non-empty string,
            "ask":   optional non-empty string}

Unknown keys anywhere are red; seat names are unique within the context.

Dispatch packet shape (what load returns)
-----------------------------------------
    {"seat": str, "kind": str, "action": str, "detail": str, "carrier": str}

Model seats carry action "skip-no-model"; mechanical seats carry action
"await-spool-receipt" (the receipt is read from the spool when it lands).
``carrier`` is always "dry_run".

Receipt record shape (what collect returns)
-------------------------------------------
    {"seat": str, "state": str, "evidence": str,
     "file": <packet basename>, "sha256": <hex of the packet file bytes>}

collect also derives a summary dict (see summarize()) that the CLI prints;
the contract's return value is the receipt record list.

Journal contract (append-only; resume = replay of settled entries)
------------------------------------------------------------------
With --journal PATH --step-id ID, one JSONL row is appended per collect:

    {"step_id": ..., "content_sha256": <hex>, "result_ref": ..., "verdict": ...}

  - ``content_sha256`` covers the full input state: canonical context bytes,
    then the sorted ``name:sha256`` lines of every packet file found on the
    spool BEFORE this collect ran.  The verdict is a pure function of that
    state, so replay is decidable;
  - rows are only ever appended; a journal this face did not write is never
    rewritten or truncated;
  - replay: a settled row with the same content_sha256 must carry the same
    verdict; a mismatch is red PH-C9-REPLAY-DIVERGE and nothing is appended;
  - idempotency: a byte-identical row is not appended twice (zero re-rows;
    the seen-set precedent of the PRM ledger);
  - carrier journals are SEPARATE volumes from the runner journal (the
    runner pins a five-key row shape and calls a mixed volume a discipline
    breach); give --journal a carrier-owned file.

Pathology registry (family prefixes, shared with the engine faces)
------------------------------------------------------------------
    PH-C7-*  misplaced or unknown shape (strict key sets, not-an-object).
    PH-C9-*  replay or conflict faults (content conflict, replay divergence).
    PH-E-*   enum / value faults (bad grammar, unknown state, duplicate seat).
    PH-D-*   engine discipline faults (non-ASCII packet file name).

Red line format (two-form signature)
------------------------------------
    RED <code> field=<dotted-path> :: <human form>
Every red found is printed; none is suppressed (full listing, no half
report).

Exit codes
----------
    0  green (no reds)
    1  red (all red lines printed; nothing raised)
    2  tool-side fault: bad usage, unreadable context or journal, or a
       journal violating the row contract.  Faults print "FAULT ..." on
       stderr and never masquerade as reds.  Malformed context bytes are a
       red (the artifact failed), not a fault.

Pure stdlib: no third-party dependency, no network, no subprocess.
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

FACE = "carriers.dry_run"
CARRIER_NAME = "dry_run"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

CARRIER_NAMES = ("builtin.std", "dry-run", "dry_run")

CONTEXT_KEYS = ("wave_id", "wave_version", "shared", "seats")
CONTEXT_OPT_KEYS = ("spool_dir",)
SEAT_KEYS = ("name",)
SEAT_OPT_KEYS = ("kind", "phase", "ask")
PACKET_KEYS = ("seat", "state", "evidence")
DISPATCH_KEYS = ("seat", "kind", "action", "detail", "carrier")

WAVE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
SEAT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

STATE_REGISTRY = ("PASS", "FAIL", "SKIPPED-honest")
KIND_REGISTRY = ("model", "mechanical")
SKIP_REASON = ("no model seat execution in this carrier; the seat ask was "
               "not dispatched (carrier=%s)" % CARRIER_NAME)

JOURNAL_KEYS = ("step_id", "content_sha256", "result_ref", "verdict")
VERDICTS = ("pass", "red")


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


def default_spool_dir(wave_id):
    """engine/spool/<wave-id>/ resolved from this file's own location."""
    engine_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(engine_dir, "spool", wave_id)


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
                    _add(reds, "PH-D-SEAT-NAME-ASCII", field + ".name",
                         "seat name %r violates %s (packet file names derive "
                         "from it; engine discipline: ASCII filenames)"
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
    spool_dir = context.get("spool_dir")
    if spool_dir is not None:
        _needs(reds, _nonempty_str(spool_dir), "PH-E-SPOOL-TYPE", "spool_dir",
               "spool_dir must be a non-empty path string when present")
    return reds


def resolve_spool_dir(context):
    """Spool dir from the context, or the engine default for the wave."""
    given = context.get("spool_dir")
    if _nonempty_str(given):
        return given
    return default_spool_dir(context["wave_id"])


def seat_kind(seat):
    """Seat kind with the contract default applied (missing = model)."""
    kind = seat.get("kind")
    return kind if kind in KIND_REGISTRY else "model"


def read_spool(spool_dir):
    """Read every top-level *.json packet on the spool.

    Returns (packets, reds); each packet is a dict with keys name, path,
    raw, sha256, record ({seat, state, evidence} when well formed, else
    None).  A missing spool dir is an empty spool: readers never create it.
    """
    packets = []
    reds = []
    if not os.path.isdir(spool_dir):
        return packets, reds
    for name in sorted(os.listdir(spool_dir)):
        if not name.endswith(".json"):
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


# ---------------------------------------------------------------- contract


def load(context):
    """Carrier contract: load(context) -> dispatch packets.

    Pure: reads nothing, writes nothing.  Context reds come back as the
    second element so the caller can fail loud before dispatching.
    """
    reds = validate_context(context)
    packets = []
    if reds:
        return packets, reds
    for seat in context["seats"]:
        kind = seat_kind(seat)
        if kind == "model":
            action = "skip-no-model"
            detail = SKIP_REASON
        else:
            action = "await-spool-receipt"
            detail = ("no gate command is executed by this carrier; the "
                      "receipt packet for this seat is read from the spool "
                      "when it lands")
        packets.append({"seat": seat["name"], "kind": kind, "action": action,
                        "detail": detail, "carrier": CARRIER_NAME})
    return packets, reds


def _skip_packet_bytes(seat_name):
    return canonical_bytes({"seat": seat_name, "state": "SKIPPED-honest",
                            "evidence": SKIP_REASON})


def collect(context):
    """Carrier contract: collect(context) -> receipts.

    Marks every model seat without a packet as SKIPPED-honest on the spool
    (the spool dir is created when absent), then reads every packet.  Return
    value: (receipts, summary, reds).
    """
    reds = validate_context(context)
    if reds:
        return [], {}, reds
    spool_dir = resolve_spool_dir(context)
    packets, spool_reds = read_spool(spool_dir)
    reds.extend(spool_reds)
    if not os.path.isdir(spool_dir):
        try:
            os.makedirs(spool_dir)
        except OSError as exc:
            _fault("spool dir cannot be created: %s" % exc)

    by_seat = {}
    for packet in packets:
        if packet["record"] is not None:
            by_seat.setdefault(packet["record"]["seat"], []).append(packet)

    skip_written = 0
    skip_preexisting = 0
    for seat in context["seats"]:
        if seat_kind(seat) != "model":
            continue
        if by_seat.get(seat["name"]):
            continue  # packet already on the spool: report it, never overwrite
        blob = _skip_packet_bytes(seat["name"])
        digest = _sha256_hex(blob)
        if any(p["sha256"] == digest for p in packets):
            skip_preexisting += 1
            continue
        target = "skip-%s-%s.json" % (seat["name"], digest[:12])
        target_path = os.path.join(spool_dir, target)
        if os.path.exists(target_path):
            try:
                with open(target_path, "rb") as handle:
                    existing = handle.read()
            except OSError as exc:
                _fault("skip packet target unreadable: %s" % exc)
            if existing == blob:
                skip_preexisting += 1
                continue
            _add(reds, "PH-C9-RECEIPT-CONFLICT", "spool.%s" % target,
                 "a file already sits at the content-addressed skip name with "
                 "different bytes; nothing is overwritten")
            continue
        with open(target_path, "wb") as handle:
            handle.write(blob)
        packets.append({"name": target, "path": target_path, "raw": blob,
                        "sha256": digest,
                        "record": {"seat": seat["name"],
                                   "state": "SKIPPED-honest",
                                   "evidence": SKIP_REASON}})
        skip_written += 1

    receipts = []
    for packet in packets:
        if packet["record"] is None:
            continue
        record = dict(packet["record"])
        record["file"] = packet["name"]
        record["sha256"] = packet["sha256"]
        receipts.append(record)

    have_receipt = set(r["seat"] for r in receipts)
    missing_mechanical = [seat["name"] for seat in context["seats"]
                          if seat_kind(seat) == "mechanical"
                          and seat["name"] not in have_receipt]
    by_state = {}
    for record in receipts:
        by_state[record["state"]] = by_state.get(record["state"], 0) + 1
    summary = {
        "carrier": CARRIER_NAME,
        "wave_id": context["wave_id"],
        "spool_dir": spool_dir,
        "packet_files": len(packets),
        "receipts": len(receipts),
        "by_state": by_state,
        "skip_written": skip_written,
        "skip_preexisting": skip_preexisting,
        "missing_mechanical": missing_mechanical,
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


def run_seat(entry):
    """Runner binding: one honest disposition for one seat.

    Writes the SKIPPED-honest packet onto the spool (idempotent by content)
    when the spool is derivable from entry["ask_path"]; never raises.
    """
    seat_name = entry.get("seat.name") if isinstance(entry, dict) else None
    ask_path = entry.get("ask_path") if isinstance(entry, dict) else None
    spool_dir = _spool_from_ask_path(ask_path)
    receipt_path = None
    note = ("built-in dry-run carrier: model seat not executed; "
            "ask staged at %s" % (ask_path if _nonempty_str(ask_path)
                                  else "<unset>"))
    if _nonempty_str(spool_dir):
        try:
            blob = _skip_packet_bytes(str(seat_name))
            digest = _sha256_hex(blob)
            target = "skip-%s-%s.json" % (seat_name, digest[:12])
            target_path = os.path.join(spool_dir, target)
            if not os.path.exists(target_path):
                with open(target_path, "wb") as handle:
                    handle.write(blob)
            receipt_path = target_path
            note = ("built-in dry-run carrier: model seat marked "
                    "SKIPPED-honest on the spool (%s); ask staged at %s"
                    % (target, ask_path))
        except OSError as exc:
            note = ("built-in dry-run carrier: model seat not executed and "
                    "skip marking failed (%s); ask staged at %s"
                    % (exc, ask_path))
    return {"disposition": "skipped-honest", "model_seat": True,
            "receipt": receipt_path, "note": note}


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


def input_state_digest(context, packets):
    """sha256 over canonical context bytes plus the sorted spool inventory.

    ``packets`` is the read_spool() list taken BEFORE any skip marking, so
    the digest names the input state the verdict is a function of.
    """
    parts = [b"dry-run-input\x00", canonical_bytes(context), b"\x00"]
    for packet in sorted(packets, key=lambda p: p["name"]):
        parts.append(("%s:%s\n" % (packet["name"], packet["sha256"]))
                     .encode("ascii"))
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
        with open(journal_path, "a", encoding="utf-8") as handle:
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
    reds = validate_context(context)
    if reds:
        return RC_RED, [red.line() for red in reds]
    packets, _spool_reds = read_spool(resolve_spool_dir(context))
    content_sha = input_state_digest(context, packets)
    receipts, summary, reds = collect(context)
    verdict = "red" if reds else "pass"
    if journal_path is not None:
        if not step_id:
            _fault("--journal requires --step-id (journal rows carry step_id "
                   "by contract)")
        result_ref = "%s#receipts=%d" % (context["wave_id"], len(receipts))
        append_journal(journal_path, step_id, content_sha, result_ref,
                       verdict, reds)
        verdict = "red" if reds else "pass"
    lines = [red.line() for red in reds]
    lines.append(json.dumps(summarize(receipts, summary), ensure_ascii=True,
                            sort_keys=True))
    if verdict == "pass":
        lines.append("GREEN %s %s" % (FACE, os.path.basename(context_path)))
    return (RC_RED if verdict == "red" else RC_GREEN), lines


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="no-model carrier face (pure stdlib; marks model seats "
                    "SKIPPED-honest on the spool, reads mechanical receipts "
                    "from the spool, never executes gates)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_load = sub.add_parser("load", help="load(context) -> dispatch packets")
    p_load.add_argument("context", help="context JSON file")
    p_load.set_defaults(func="load")
    p_collect = sub.add_parser("collect",
                               help="collect(context) -> receipts")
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
    elif args.func == "collect":
        rc, lines = collect_file(args.context, journal_path=args.journal,
                                 step_id=args.step_id)
        for line in lines:
            print(line)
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


def _mini_context(seats=None, spool_dir=None):
    context = {
        "wave_id": "mini-wave",
        "wave_version": "1.0.0",
        "shared": None,
        "seats": [
            {"name": "intake", "kind": "model",
             "phase": "intake", "ask": "Summarize the shared document."},
            {"name": "json-check", "kind": "mechanical",
             "phase": "intake", "ask": "Run the json check."},
        ],
    }
    if seats is not None:
        context["seats"] = seats
    if spool_dir is not None:
        context["spool_dir"] = spool_dir
    return context


def _write_packet(spool_dir, seat, state, evidence, name=None):
    blob = canonical_bytes({"seat": seat, "state": state,
                            "evidence": evidence})
    if name is None:
        name = "receipt-%s-%s.json" % (seat, _sha256_hex(blob)[:12])
    path = os.path.join(spool_dir, name)
    with open(path, "wb") as handle:
        handle.write(blob)
    return path


def run_selftest():
    """Run the selftest vectors; rc0 iff every vector passes."""
    results = []
    tmp = tempfile.mkdtemp(prefix="dry_run_selftest_")
    try:
        spool = os.path.join(tmp, "spool", "mini-wave")

        # v01 load: one dispatch packet per seat, strict shape.
        packets, reds = load(_mini_context())
        ok = (not reds and len(packets) == 2
              and all(sorted(p.keys()) == sorted(DISPATCH_KEYS)
                      for p in packets)
              and packets[0]["action"] == "skip-no-model"
              and packets[1]["action"] == "await-spool-receipt"
              and all(p["carrier"] == CARRIER_NAME for p in packets))
        results.append(_report(
            "v01", "load returns one strict dispatch packet per seat", ok,
            "2 packets, model=skip-no-model, mechanical=await-spool-receipt",
            [r.line() for r in reds]))

        # v02 collect: model seat marked SKIPPED-honest on the spool.
        context = _mini_context(spool_dir=spool)
        receipts, summary, reds = collect(context)
        skip_records = [r for r in receipts if r["seat"] == "intake"]
        ok = (not reds and len(skip_records) == 1
              and skip_records[0]["state"] == "SKIPPED-honest"
              and "not dispatched" in skip_records[0]["evidence"]
              and summary["skip_written"] == 1
              and os.path.isfile(os.path.join(spool,
                                              skip_records[0]["file"])))
        results.append(_report(
            "v02", "collect marks the model seat SKIPPED-honest on the spool",
            ok, "1 skip packet with the reason in evidence",
            [r.line() for r in reds]))

        # v03 collect: mechanical receipt read from the spool, not invented.
        _write_packet(spool, "json-check", "PASS", "gate rc0")
        receipts, summary, reds = collect(context)
        mech = [r for r in receipts if r["seat"] == "json-check"]
        ok = (not reds and len(mech) == 1 and mech[0]["state"] == "PASS"
              and summary["by_state"].get("PASS") == 1
              and summary["missing_mechanical"] == [])
        results.append(_report(
            "v03", "mechanical receipt read from the spool", ok,
            "PASS packet ingested, missing_mechanical empty",
            [r.line() for r in reds]
            + [json.dumps(summary, sort_keys=True)]))

        # v04 model seat with an existing packet is never overwritten.
        _write_packet(spool, "intake", "PASS", "ran under another carrier")
        before = sorted(os.listdir(spool))
        receipts, summary, reds = collect(context)
        intake = [r for r in receipts if r["seat"] == "intake"]
        after = sorted(os.listdir(spool))
        ok = (not reds
              and any(r["state"] == "PASS" for r in intake)
              and summary["skip_written"] == 0 and before == after)
        results.append(_report(
            "v04", "existing model packet is reported, not overwritten", ok,
            "PASS kept alongside the earlier skip, zero writes, spool "
            "unchanged",
            [r.line() for r in reds]))

        # v05 idempotent re-collect: same bytes, no new files.
        before = sorted(os.listdir(spool))
        _receipts2, summary2, reds2 = collect(context)
        after = sorted(os.listdir(spool))
        ok = (not reds2 and before == after
              and summary2["skip_written"] == 0
              and summary2["skip_preexisting"] == 0)
        results.append(_report(
            "v05", "re-collect is idempotent (no packet rewritten)", ok,
            "spool inventory unchanged, zero writes",
            [r.line() for r in reds2]))

        # v06 context reds: unknown kind, duplicate seat, unsafe name.
        bad = _mini_context(seats=[
            {"name": "intake", "kind": "llm"},
            {"name": "intake"},
            {"name": "../escape"},
        ])
        reds = validate_context(bad)
        want = [("PH-E-SEAT-KIND", "seats[0].kind"),
                ("PH-E-SEAT-DUP", "seats[1].name"),
                ("PH-D-SEAT-NAME-ASCII", "seats[2].name")]
        ok = all(any(r.code == code and r.field == field for r in reds)
                 for code, field in want)
        results.append(_report(
            "v06", "context reds name code and field", ok,
            "; ".join("%s %s" % wh for wh in want),
            [r.line() for r in reds]))

        # v07 malformed spool packets: full listing, named fields.
        with open(os.path.join(spool, "broken.json"), "wb") as handle:
            handle.write(b"{\"seat\": \"x\"}")
        with open(os.path.join(spool, "badstate.json"), "wb") as handle:
            handle.write(canonical_bytes({"seat": "y", "state": "MAYBE",
                                          "evidence": "e"}))
        _receipts3, _summary3, reds3 = collect(context)
        want_codes = ("PH-C7-PACKET-MISSINGKEY", "PH-E-PACKET-STATE")
        got_codes = set(r.code for r in reds3)
        ok = all(code in got_codes for code in want_codes)
        results.append(_report(
            "v07", "malformed spool packets listed, not suppressed", ok,
            "PH-C7-PACKET-MISSINGKEY + PH-E-PACKET-STATE present",
            [r.line() for r in reds3]))

        # v08 skip conflict: target name held by different bytes.
        conflict_spool = os.path.join(tmp, "spool", "conflict")
        os.makedirs(conflict_spool, exist_ok=True)
        blob = _skip_packet_bytes("solo")
        digest = _sha256_hex(blob)
        with open(os.path.join(conflict_spool,
                               "skip-solo-%s.json" % digest[:12]),
                  "wb") as handle:
            handle.write(b"{different bytes}")
        context8 = _mini_context(seats=[{"name": "solo", "kind": "model"}],
                                 spool_dir=conflict_spool)
        _receipts4, _summary4, reds4 = collect(copy.deepcopy(context8))
        ok = any(r.code == "PH-C9-RECEIPT-CONFLICT"
                 and r.field.startswith("spool.skip-solo-") for r in reds4)
        results.append(_report(
            "v08", "skip name held by different bytes is a conflict red", ok,
            "PH-C9-RECEIPT-CONFLICT field=spool.skip-solo-...",
            [r.line() for r in reds4]))

        # v09 journal: append, zero re-rows, replay divergence.
        context9 = _mini_context(
            seats=[{"name": "only", "kind": "model"}],
            spool_dir=os.path.join(tmp, "spool", "jwave"))
        os.makedirs(context9["spool_dir"], exist_ok=True)
        packets9, _r9 = read_spool(context9["spool_dir"])
        content_sha = input_state_digest(context9, packets9)
        journal = os.path.join(tmp, "journal.jsonl")
        reds9 = []
        ok = append_journal(journal, "s1", content_sha, "mini-wave#receipts=1",
                            "pass", reds9)
        ok = ok and append_journal(journal, "s1", content_sha,
                                   "mini-wave#receipts=1", "pass", reds9)
        rows_after_same = len(_journal_rows(journal))
        diverged_append = append_journal(journal, "s2", content_sha,
                                         "mini-wave#receipts=1", "red", reds9)
        diverge = any(r.code == "PH-C9-REPLAY-DIVERGE" for r in reds9)
        rows_final = len(_journal_rows(journal))
        ok = (ok and diverged_append is False and diverge
              and rows_after_same == 1 and rows_final == 1)
        results.append(_report(
            "v09", "journal append + zero re-rows + replay divergence", ok,
            "1 row after idempotent append, divergence refused (rc False), "
            "nothing appended",
            [r.line() for r in reds9] + ["rows=%d" % rows_final]))

        # v10 runner binding: CARRIER_NAMES covers the built-in face name and
        # run_seat settles skipped-honest with a spool packet.
        ok = "builtin.std" in CARRIER_NAMES and "dry_run" in CARRIER_NAMES
        asks = os.path.join(tmp, "spool", "bindwave", "asks")
        os.makedirs(asks, exist_ok=True)
        ask_path = os.path.join(asks, "0-solo.md")
        with open(ask_path, "w", encoding="ascii") as handle:
            handle.write("rendered ask\n")
        entry = {"seat.name": "solo", "phase.name": "p0",
                 "ask_path": ask_path, "ask_sha256": "0" * 64}
        disp = run_seat(dict(entry))
        disp2 = run_seat(dict(entry))
        packets_bind, _rb = read_spool(os.path.dirname(asks))
        ok = (ok and disp["disposition"] == "skipped-honest"
              and disp["model_seat"] is True
              and disp["receipt"] == disp2["receipt"]
              and len(packets_bind) == 1
              and packets_bind[0]["record"]["state"] == "SKIPPED-honest"
              and run_seat({})["receipt"] is None)
        results.append(_report(
            "v10", "runner binding: run_seat settles skipped-honest with a "
                   "spool packet and is idempotent", ok,
            "skipped-honest, one skip packet, no packet on unset ask_path",
            [json.dumps(disp, sort_keys=True)]
            + [r.line() for r in _rb]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


if __name__ == "__main__":
    sys.exit(main())
