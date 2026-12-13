#!/usr/bin/env python3
# -*- coding: ascii -*-
"""carrier face: receipt_collect -- the spool poller (engine face: carriers.receipt_collect).

Carrier contract (the openness interface)
-----------------------------------------
A carrier face serves a wave's seats without the runner knowing anything
about how.  This module carries BOTH binding surfaces:

  1. The carrier contract every third-party carrier implements:

         load(context)    -> dispatch packets   (list of dicts, pure)
         collect(context) -> receipts           (list of dicts)

     This face dispatches nothing: ``load`` returns an empty packet list
     (a poller has no seat asks of its own) and ``collect`` is ONE poll
     pass -- it ingests the receipt packets that have landed on the spool
     since the last pass and returns the collected receipts.  "Watching"
     the spool is the runner calling ``collect`` repeatedly (or the CLI
     with --interval/--duration).  A THIRD carrier (for example a ZCode-
     host adapter) implements the same two functions and is added by
     dropping one file in engine/carriers/ -- the runner is never touched.
     engine/carriers/README.md is the master copy of the openness contract.

  2. The runner binding consumed by rwf_run._resolve_carrier (registered
     plugin first: engine/plugins/carrier.py; built-in fallback:
     engine/carriers/dry_run.py):

         CARRIER_NAMES          tuple of face names served
         run_seat(entry)        -> one disposition dict per seat:
                {"disposition": str, "model_seat": bool,
                 "receipt": path or None, "note": str}

     ``entry`` carries {"seat.name", "phase.name", "ask_path", "ask_sha256"};
     the spool dir is derived from ask_path (the runner stages rendered asks
     under <spool>/asks/).  run_seat polls the spool once for this seat's
     packet: landed -> "executed" (the receipt exists; the poller itself
     executed nothing and says so in ``note``); not landed -> honest
     "skipped-honest", never a fabricated receipt.  run_seat never raises.

What the poller does
--------------------
One pass, per spool:

  1. read every top-level ``*.json`` receipt packet (shape below);
  2. ingest each well-formed packet idempotently by the sha256 of its raw
     bytes: a sha already settled in the ledger is skipped (zero re-rows),
     a new sha appends one ledger row;
  3. never ingest a malformed packet: it is red, named by file and field,
     and its sha never enters the ledger;
  4. return the collected receipt records plus a summary for the runner.

Spool contract (shared by every writer and reader)
--------------------------------------------------
The spool dir is ``engine/spool/<wave-id>/`` by default (resolved from this
file's own location), or the ``spool_dir`` given in the context.  Packets
live at the spool TOP LEVEL: each ``*.json`` file there is ONE seat receipt
packet (subdirectories ``asks/``, ``gates/``, ``prm/`` belong to the runner
and are not swept; ``.md`` ask files and ``.jsonl`` ledger files never parse
as packets):

    {"seat": <non-empty str>, "state": <non-empty str>, "evidence": <non-empty str>}

Exact key set; unknown and missing keys are both red.  ``state`` must be in
the registry below.  Packet file names must be ASCII (engine discipline:
ASCII filenames).

    state registry: "PASS" | "FAIL" | "SKIPPED-honest"

The poller's own bookkeeping lives in ``_collect_ledger.jsonl`` in the
spool dir -- the leading ``_`` and the ``.jsonl`` suffix keep it
invisible to every packet reader (including this one).  One JSONL row per
ingest, exactly these keys, all non-empty strings:

    {"sha256": <hex of the packet bytes>, "seat": ..., "source": <file basename>}

Rows are only ever appended; a row that violates this shape is a FAULT
(tool-side state, named by line number); a byte-identical row is never
appended twice.  Resume = replay: the settled sha set read at pass start is
what makes re-polls no-ops.

Spool dir presence
------------------
An explicit ``spool_dir`` in the context that does not exist is a FAULT
(the caller asserted a directory that is not there).  The default spool dir
may legitimately not exist yet (nothing has landed): that is zero receipts,
green, and the summary says ``spool_dir_absent``.  The poller never creates
directories -- it reads.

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
                    (the poller matches packet seats against it),
            "kind":  "model" | "mechanical"  (optional; missing = "model"),
            "phase": optional non-empty string,
            "ask":   optional non-empty string}

Unknown keys anywhere are red; seat names are unique within the context.
``seats`` is informational for the poller (context seats without a packet
are listed in the summary as ``seats_without_packet``); packets name their
own seat.

Dispatch packets (what load returns)
------------------------------------
Always the empty list: a poller dispatches no seats.  Documented here so a
runner that logs the dispatch plan shows the honest zero.

Receipt record shape (what collect returns)
-------------------------------------------
    {"seat": str, "state": str, "evidence": str,
     "file": <packet basename>, "sha256": <hex of the packet file bytes>}

collect also derives a summary dict (see summarize()) that the CLI prints;
the contract's return value is the receipt record list.

Journal contract (append-only; resume = replay of settled entries)
------------------------------------------------------------------
With --journal PATH --step-id ID, one JSONL row is appended per poll pass:

    {"step_id": ..., "content_sha256": <hex>, "result_ref": ..., "verdict": ...}

  - ``content_sha256`` covers the full input state: canonical context
    bytes, the sorted ``name:sha256`` lines of every packet file found this
    pass, and the sorted ledger sha set AS OF PASS START.  The verdict is a
    pure function of that state, so replay is decidable; a watch loop
    therefore appends a row only when the state actually changes;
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
    PH-C9-*  replay faults (replay divergence).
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
    2  tool-side fault: bad usage, unreadable context, journal, or ledger,
       an explicit spool_dir that does not exist.  Faults print "FAULT ..."
       on stderr and never masquerade as reds.  Malformed context bytes are
       a red (the artifact failed), not a fault.

Pure stdlib: no third-party dependency, no network, no subprocess.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time

FACE = "carriers.receipt_collect"
CARRIER_NAME = "receipt_collect"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

CARRIER_NAMES = ("receipt-collect", "receipt_collect")

CONTEXT_KEYS = ("wave_id", "wave_version", "shared", "seats")
CONTEXT_OPT_KEYS = ("spool_dir",)
SEAT_KEYS = ("name",)
SEAT_OPT_KEYS = ("kind", "phase", "ask")
PACKET_KEYS = ("seat", "state", "evidence")
LEDGER_KEYS = ("sha256", "seat", "source")

WAVE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
SEAT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

STATE_REGISTRY = ("PASS", "FAIL", "SKIPPED-honest")
KIND_REGISTRY = ("model", "mechanical")

LEDGER_NAME = "_collect_ledger.jsonl"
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
                         "seat name %r violates %s (engine discipline: "
                         "ASCII filenames)"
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
        if not name.endswith(".json") or name == LEDGER_NAME:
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


# ------------------------------------------------------------------ ledger


def ledger_path(spool_dir):
    """The poller's bookkeeping file inside the spool dir."""
    return os.path.join(spool_dir, LEDGER_NAME)


def read_ledger(spool_dir):
    """Read the settled ingest ledger; [] when absent.

    A ledger that violates the row shape is a FAULT: this file is tool-side
    state written by this face, not a third-party artifact.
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
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=True) + "\n")
    return True


# ---------------------------------------------------------------- contract


def load(context):
    """Carrier contract: load(context) -> dispatch packets.

    A poller dispatches no seats: the returned list is always empty.  The
    empty result is honest, not an omission.
    """
    reds = validate_context(context)
    return [], reds


def collect(context):
    """Carrier contract: collect(context) -> receipts (one poll pass).

    Ingests every well-formed packet whose sha256 is not yet settled,
    appends one ledger row per new sha, and returns
    (receipts, summary, reds).  Malformed packets are red and never enter
    the ledger; valid packets on the same pass still ingest.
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
            continue  # malformed: red above, never ingested
        if packet["sha256"] in settled_shas:
            continue  # settled: zero re-rows
        row = {"sha256": packet["sha256"],
               "seat": packet["record"]["seat"],
               "source": packet["name"]}
        if append_ledger(spool_dir, row):
            settled_shas.add(packet["sha256"])
            new_ingested += 1

    receipts = []
    for packet in packets:
        if packet["record"] is None:
            continue
        record = dict(packet["record"])
        record["file"] = packet["name"]
        record["sha256"] = packet["sha256"]
        receipts.append(record)

    by_sha_seat = {}
    for record in receipts:
        by_sha_seat.setdefault(record["seat"], set()).add(record["sha256"])
    dup_seats = sorted(seat for seat, shas in by_sha_seat.items()
                       if len(shas) > 1)
    by_state = {}
    for record in receipts:
        by_state[record["state"]] = by_state.get(record["state"], 0) + 1
    context_seats = set(s["name"] for s in context.get("seats", [])
                        if _nonempty_str(s.get("name")))
    summary = {
        "carrier": CARRIER_NAME,
        "wave_id": context["wave_id"],
        "spool_dir": spool_dir,
        "spool_dir_absent": absent,
        "packet_files": len(packets),
        "receipts": len(receipts),
        "by_state": by_state,
        "new_ingested": new_ingested,
        "settled_skipped": len(receipts) - new_ingested,
        "ledger_rows": len(settled_rows) + new_ingested,
        "dup_seats": dup_seats,
        "seats_without_packet": sorted(context_seats
                                       - set(by_sha_seat.keys())),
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
    """Runner binding: poll the spool once for this seat's packet.

    Landed -> disposition "executed" with the packet path in ``receipt``
    (the poller itself executed nothing; the note says who wrote the
    packet).  Not landed -> honest "skipped-honest", no fabricated packet.
    Never raises.
    """
    seat_name = entry.get("seat.name") if isinstance(entry, dict) else None
    ask_path = entry.get("ask_path") if isinstance(entry, dict) else None
    spool_dir = _spool_from_ask_path(ask_path)
    note = ("poller carrier: no spool derivable (ask_path %s); nothing "
            "polled, nothing fabricated"
            % (ask_path if _nonempty_str(ask_path) else "<unset>"))
    if _nonempty_str(spool_dir):
        packets, reds = read_spool(spool_dir)
        hits = [p for p in packets
                if p["record"] is not None and p["record"]["seat"] == seat_name]
        if hits:
            packet = hits[0]
            note = ("poller carrier: receipt packet %s landed (state %s, "
                    "writer evidence %s); the poller executed nothing itself"
                    % (packet["name"], packet["record"]["state"],
                       _clip(packet["record"]["evidence"], 32)))
            return {"disposition": "executed", "model_seat": True,
                    "receipt": packet["path"], "note": note}
        bad = len(reds)
        note = ("poller carrier: no receipt packet for seat %r has landed "
                "yet (%d malformed packet(s) seen); settled skipped-honest, "
                "nothing fabricated" % (seat_name, bad))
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
    parts = [b"receipt-collect-input\x00", canonical_bytes(context), b"\x00"]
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


def poll_once(context, journal_path=None, step_id=None):
    """One poll pass; returns (rc, lines to print)."""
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
        verdict = "red" if reds else "pass"
    lines = [red.line() for red in reds]
    lines.append(json.dumps(summarize(receipts, summary), ensure_ascii=True,
                            sort_keys=True))
    if verdict == "pass":
        lines.append("GREEN %s" % FACE)
    return (RC_RED if verdict == "red" else RC_GREEN), lines


def collect_file(context_path, journal_path=None, step_id=None,
                 interval=None, duration=None):
    """CLI body of collect: one pass, or a watch loop when interval given."""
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
    if interval is None:
        rc, lines = poll_once(context, journal_path=journal_path,
                              step_id=step_id)
        for line in lines:
            print(line)
        return rc
    if interval <= 0:
        _fault("--interval must be > 0")
    if duration is None:
        _fault("--interval requires --duration (a watch is bounded; an "
               "unbounded poll loop is a cap violation)")
    if duration <= 0:
        _fault("--duration must be > 0 when given")
    deadline = time.time() + duration
    rc = RC_GREEN
    passes = 0
    while True:
        passes += 1
        rc, lines = poll_once(context, journal_path=journal_path,
                              step_id=step_id)
        print("PASS %d rc=%d" % (passes, rc))
        for line in lines:
            print(line)
        if time.time() >= deadline:
            break
        time.sleep(min(interval, max(0.0, deadline - time.time())))
    return rc


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="spool poller carrier face (pure stdlib; ingests receipt "
                    "packets idempotently by content sha, emits a collected "
                    "summary for the runner)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_load = sub.add_parser("load", help="load(context) -> dispatch packets "
                                         "(always empty for the poller)")
    p_load.add_argument("context", help="context JSON file")
    p_load.set_defaults(func="load")
    p_collect = sub.add_parser("collect",
                               help="collect(context) -> receipts "
                                    "(one poll pass; --interval watches)")
    p_collect.add_argument("context", help="context JSON file")
    p_collect.add_argument(
        "--journal", default=None,
        help="append-only carrier journal JSONL (rows: step_id, "
             "content_sha256, result_ref, verdict)")
    p_collect.add_argument(
        "--step-id", default=None,
        help="step identity carried on the journal row (required with "
             "--journal)")
    p_collect.add_argument(
        "--interval", type=float, default=None,
        help="seconds between poll passes (watch mode)")
    p_collect.add_argument(
        "--duration", type=float, default=None,
        help="total watch seconds (with --interval; omitted = one pass)")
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
        rc = collect_file(args.context, journal_path=args.journal,
                          step_id=args.step_id, interval=args.interval,
                          duration=args.duration)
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
            {"name": "intake", "kind": "model"},
            {"name": "json-check", "kind": "mechanical"},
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
    tmp = tempfile.mkdtemp(prefix="receipt_collect_selftest_")
    try:
        spool = os.path.join(tmp, "spool", "mini-wave")
        os.makedirs(spool, exist_ok=True)
        context = _mini_context(spool_dir=spool)

        # v01 load dispatches nothing.
        packets, reds = load(context)
        ok = not reds and packets == []
        results.append(_report(
            "v01", "load returns the honest empty dispatch", ok,
            "0 packets, 0 reds", [r.line() for r in reds]))

        # v02 first poll ingests seeded packets; summary counts hold.
        _write_packet(spool, "intake", "SKIPPED-honest", "no model")
        _write_packet(spool, "json-check", "PASS", "gate rc0")
        _write_packet(spool, "json-check", "FAIL", "gate rc1", name="z.receipt.json")
        receipts, summary, reds = collect(context)
        ok = (not reds and summary["receipts"] == 3
              and summary["new_ingested"] == 3
              and summary["by_state"].get("PASS") == 1
              and summary["by_state"].get("FAIL") == 1
              and summary["dup_seats"] == ["json-check"]
              and summary["seats_without_packet"] == [])
        results.append(_report(
            "v02", "first poll ingests three packets", ok,
            "receipts=3 new=3 dup_seats=[json-check]",
            [r.line() for r in reds]
            + [json.dumps(summary, sort_keys=True)]))

        # v03 re-poll is a no-op (idempotent by content sha).
        before_ledger = read_ledger(spool)
        receipts2, summary2, reds2 = collect(context)
        after_ledger = read_ledger(spool)
        ok = (not reds2 and summary2["new_ingested"] == 0
              and summary2["settled_skipped"] == 3
              and len(before_ledger) == 3 and len(after_ledger) == 3
              and summary2["receipts"] == 3)
        results.append(_report(
            "v03", "re-poll settles by sha, zero re-rows", ok,
            "new=0 settled=3 ledger stable at 3 rows",
            [r.line() for r in reds2]))

        # v04 a packet that lands between polls is ingested next pass.
        _write_packet(spool, "late-seat", "PASS", "landed late")
        _receipts3, summary3, reds3 = collect(context)
        ok = (not reds3 and summary3["new_ingested"] == 1
              and summary3["receipts"] == 4)
        results.append(_report(
            "v04", "a packet landing between polls is ingested", ok,
            "new=1 receipts=4", [r.line() for r in reds3]))

        # v05 byte-identical content under a second name ingests once.
        _write_packet(spool, "json-check", "PASS", "gate rc0",
                      name="copy.receipt.json")
        _receipts4, summary4, reds4 = collect(context)
        ok = (not reds4 and summary4["new_ingested"] == 0
              and summary4["packet_files"] == 5
              and summary4["receipts"] == 5)
        results.append(_report(
            "v05", "duplicate content under a new name adds no ledger row",
            ok, "new=0 (same sha), files=5 receipts=5",
            [r.line() for r in reds4]
            + [json.dumps(summary4, sort_keys=True)]))

        # v06 malformed packets: red named, never ingested; valid ones ingest.
        with open(os.path.join(spool, "broken.json"), "wb") as handle:
            handle.write(b"{\"seat\": \"x\"}")
        with open(os.path.join(spool, "badstate.json"), "wb") as handle:
            handle.write(canonical_bytes({"seat": "y", "state": "MAYBE",
                                          "evidence": "e"}))
        _write_packet(spool, "good-seat", "PASS", "fine")
        _receipts5, summary5, reds5 = collect(context)
        codes = set(r.code for r in reds5)
        ledger_after = read_ledger(spool)
        bad_shas = set()
        for name in ("broken.json", "badstate.json"):
            with open(os.path.join(spool, name), "rb") as handle:
                bad_shas.add(_sha256_hex(handle.read()))
        ok = ({"PH-C7-PACKET-MISSINGKEY", "PH-E-PACKET-STATE"} <= codes
              and summary5["new_ingested"] == 1
              and not (bad_shas & set(row["sha256"]
                                      for row in ledger_after)))
        results.append(_report(
            "v06", "malformed packets are red and never enter the ledger",
            ok, "two named reds; valid packet still ingested",
            [r.line() for r in reds5]))

        # v07 absent default spool dir is zero receipts, green.  The probe
        # uses the DEFAULT resolution (no spool_dir in the context) with a
        # throwaway wave id; the poller only reads, so it never touches the
        # engine tree.
        probe_id = "selftest-absent-%012x" % (
            int.from_bytes(os.urandom(6), "big"),)
        probe_context = _mini_context(seats=[{"name": "intake"}])
        probe_context["wave_id"] = probe_id
        probe_dir = default_spool_dir(probe_id)
        ok = (probe_dir.endswith(os.path.join("spool", probe_id))
              and not os.path.exists(probe_dir))
        _receipts6, summary6, reds6 = collect(probe_context)
        ok = (ok and not reds6 and summary6["spool_dir_absent"] is True
              and summary6["receipts"] == 0)
        results.append(_report(
            "v07", "absent default spool dir is zero receipts, green", ok,
            "default resolves under engine/spool/<wave-id>; "
            "spool_dir_absent=true receipts=0",
            [r.line() for r in reds6]
            + [json.dumps(summary6, sort_keys=True)]))

        # v08 explicit spool_dir missing is a FAULT (tool-side, rc2).
        bad_context = _mini_context(spool_dir=os.path.join(tmp, "nope"))
        faulted = False
        try:
            collect(bad_context)
        except SystemExit as exc:
            faulted = exc.code == RC_FAULT
        results.append(_report(
            "v08", "explicit spool_dir that does not exist is a FAULT",
            faulted, "SystemExit rc=2", ["faulted=%s" % faulted]))

        # v09 journal: append, zero re-rows, replay divergence.
        context9 = _mini_context(spool_dir=os.path.join(tmp, "spool", "jw"))
        os.makedirs(context9["spool_dir"], exist_ok=True)
        _write_packet(context9["spool_dir"], "only", "PASS", "rc0")
        packets9, _r9 = read_spool(context9["spool_dir"])
        settled9 = set(row["sha256"] for row in read_ledger(
            context9["spool_dir"]))
        content_sha = input_state_digest(context9, packets9, settled9)
        journal = os.path.join(tmp, "journal.jsonl")
        reds9 = []
        ok = append_journal(journal, "s1", content_sha,
                            "mini-wave#ingested=1/settled=0", "pass", reds9)
        ok = ok and append_journal(journal, "s1", content_sha,
                                   "mini-wave#ingested=1/settled=0", "pass",
                                   reds9)
        rows_after_same = len(_journal_rows(journal))
        diverged_append = append_journal(journal, "s2", content_sha,
                                         "mini-wave#ingested=1/settled=0",
                                         "red", reds9)
        diverge = any(r.code == "PH-C9-REPLAY-DIVERGE" for r in reds9)
        rows_final = len(_journal_rows(journal))
        ok = (ok and diverged_append is False and diverge
              and rows_after_same == 1 and rows_final == 1)
        results.append(_report(
            "v09", "journal append + zero re-rows + replay divergence", ok,
            "1 row after idempotent append, divergence refused (rc False), "
            "nothing appended",
            [r.line() for r in reds9] + ["rows=%d" % rows_final]))

        # v10 ledger row-shape violation is a FAULT; bookkeeping invisible
        # to packet readers; runner binding settles honestly both ways.
        spool10 = os.path.join(tmp, "spool", "ledgerwave")
        os.makedirs(spool10, exist_ok=True)
        _write_packet(spool10, "s", "PASS", "rc0")
        with open(os.path.join(spool10, LEDGER_NAME), "w",
                  encoding="ascii") as handle:
            handle.write("{\"sha256\": \"zz\"}\n")
        faulted = False
        try:
            read_ledger(spool10)
        except SystemExit as exc:
            faulted = exc.code == RC_FAULT
        os.remove(os.path.join(spool10, LEDGER_NAME))
        asks10 = os.path.join(spool10, "asks")
        os.makedirs(asks10, exist_ok=True)
        ask_path = os.path.join(asks10, "0-s.md")
        with open(ask_path, "w", encoding="ascii") as handle:
            handle.write("rendered ask\n")
        entry = {"seat.name": "s", "phase.name": "p", "ask_path": ask_path,
                 "ask_sha256": "0" * 64}
        disp_hit = run_seat(dict(entry))
        entry2 = dict(entry)
        entry2["seat.name"] = "ghost"
        disp_miss = run_seat(entry2)
        ok = (faulted
              and disp_hit["disposition"] == "executed"
              and disp_hit["receipt"] is not None
              and disp_miss["disposition"] == "skipped-honest"
              and disp_miss["receipt"] is None
              and "receipt-collect" in CARRIER_NAMES)
        results.append(_report(
            "v10", "ledger violation is FAULT; bookkeeping invisible; "
                   "run_seat honest on hit and miss", ok,
            "rc2 on bad ledger; executed with receipt; skipped-honest "
            "without; CARRIER_NAMES carries the poller face",
            [json.dumps(disp_hit, sort_keys=True),
             json.dumps(disp_miss, sort_keys=True)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_GREEN if passed == total else RC_RED


if __name__ == "__main__":
    sys.exit(main())
