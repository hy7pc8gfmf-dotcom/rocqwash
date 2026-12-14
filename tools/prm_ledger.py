#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_ledger.py - PRM calibration ledger for docs/prm-calibration-ledger.jsonl.

Purpose.  Single append/read port of the PRM calibration-round ledger (one
  JSON object per line, schema rocqwash-prm-ledger/1, append-only).  --append
  validates a caller-written round record (round/rubric_ver/domain/pilot_n/
  metrics/verdict(admitted|not-admitted|pending)/actor/batch) and appends
  exactly one row through the experience-bus port's idempotent seen set, so
  a rerun writes zero new rows.  --read reads rows back with an optional
  --domain filter (zero matches are data, never an error); --state --domain D
  reports {domain, admission_state, last_round} where admission_state is the
  most recently recorded verdict for the domain.  --stats folds the whole
  ledger into one canonical aggregate line {domains, rows, total_domains}
  where each domain carries its admission_state/last_round (the state
  face's law, per domain), its verdict tallies, and its first/last row
  ordinals: the one-call answer to where every domain stands.  --recover
  performs explicit torn-tail crash recovery: it classifies the ledger
  lines in file order, refuses interior damage rc 9, and for a torn tail
  backs the whole file up byte-for-byte, truncates the ledger to the
  last committed row's newline, and quarantines the torn bytes verbatim
  (--dry-run prints the same plan plus a bounded tail preview and writes
  nothing; a clean ledger is idempotent data, quarantined_bytes 0 and no
  sidecars).

Interface.  `prm_ledger.py --append P | --read [--domain D] | --state
  --domain D [--ledger P] | --stats [--domain D] | --recover [--dry-run]
  | --selftest`.  Exactly one action flag per run.

Dependencies.  Python 3 standard library only; zero network; zero subprocess;
  plain JSONL with one-process-at-a-time discipline; the fingerprint helper
  stays byte-identical to tools/exp_port.py (the seen-set key contract).

Evidence.  --selftest on temporary fixtures: happy-path append carrying the
  actor verbatim, rerun idempotence (zero new rows, bytes hold), the
  fingerprint-axis skip, the domain read filter with zero-match-as-data, the
  state face across a newer round and a same-round re-verdict, corrupt
  record and corrupt ledger fail loud without writing, invalid record fields
  fail loud (verdict vocabulary, missing/blank actor, unknown keys, bad
  pilot_n, non-finite metric, null round), append-only prefix hold,
  absent-ledger read/state loud, nested ledger-directory creation, and the
  usage face.  Stats face: the aggregate exact over interleaved fixtures
  (tallies, first/last ordinals, admission_state/last_round), the cross-face
  pin (every stats domain equals its --state answer), --domain narrowing
  with zero-match rc 9, one canonical sorted-key line with ledger byte-hold,
  rerun determinism, a corrupt verdict anywhere in the counted rows rc 9,
  usage conflicts, empty-ledger empty map and absent-ledger rc 9.  Recover
  face: torn-tail recovery checked byte-for-byte (backup equals the
  pre-recover bytes, quarantine holds the torn tail verbatim, --read lists
  the kept rows), clean-rerun idempotence (quarantined_bytes 0, no new
  sidecars, bytes hold), interior-corruption refusal naming the line with
  the file untouched, dry-run zero-write plan, the append/tear/recover/
  re-append closed loop proving the seen set survives, usage conflicts and
  absent-ledger rc 9, plus the clean-with-trailing-blank, unterminated-row
  and all-corrupt tail rulings and a sidecar collision refusal under a
  frozen clock.

Exit-codes.  0 appended / duplicate-skip / read, state, or stats answered
  (matches are data; an existing-but-empty ledger stats to the empty map),
  recover completed, cleanly idempotent, or dry-run planned; 1 selftest
  red; 2 usage error; 9 missing or corrupt input (including a counted row
  whose verdict sits outside the vocabulary, an absent ledger under
  recover, interior damage a recover refuses, or an already existing
  recover sidecar).
"""
# Design notes (kept outside the five-field block: annotation-standard
# budget discipline):
#
# Blind-eval law (one) and provenance separation (law two)
#   The actor is a mandatory record field and rides every row verbatim, so
#   the ledger always shows which seat claimed a verdict.  The actor also
#   sits inside the fingerprint carriers: the same measured round judged
#   through two provenance channels (seat path vs mcp path) appends as two
#   distinct rows, keeping cross-channel variance visible as a calibration
#   metric instead of being swallowed by the seen set.  A rerun of the same
#   record bytes still dedupes on both axes, so idempotence is unchanged.
#
# Recording order is the time axis
#   The ledger is append-only; admission_state for a domain is the verdict
#   of the last matching row in file order, which also resolves a same-round
#   re-verdict (the later recording wins).  No timestamps are compared.
#
# The stats face is one fold, not N calls
#   --stats answers "where does every domain stand" in one canon() sorted-
#   key line, applying the state face's law to every domain at once (the
#   last matching row in file order wins; a same-round re-verdict resolves
#   to the later recording), so the per-domain --state loop and its
#   out-of-face folding become one deterministic read.  An existing-but-
#   empty ledger is data (rc 0 with the empty map, the route --rows
#   empty-batch law); an absent ledger exits 9 like read/state; --domain
#   narrows the fold and zero-matches exit 9 (an unrecorded state is never
#   invented); a counted row whose verdict is outside the vocabulary is
#   CorruptLedger rc 9 no matter its position (fail loud, never a silent
#   bucket).  The fold is read-only: it never rewrites the ledger.
#
# Strict record shape
#   Exactly the eight declared fields: all present, no unknown keys, verdict
#   from the three-word vocabulary, pilot_n a non-negative integer (bools
#   refused), metrics a JSON object with finite numbers only.  Every other
#   shape exits 9 before any write (fail loud, never a silent coercion).
#
# Ledger resolution
#   --ledger wins; otherwise the in-repo default
#   <repo>/docs/prm-calibration-ledger.jsonl (this file lives in tools/).
#   An append creates the parent directories; a read or state on an absent
#   ledger exits 9 (loud, no silent empty).
#
# Torn-tail recovery (recover face)
#   Every committed row is canon(entry) + "\n", so a crash mid-append can
#   only damage bytes after the last committed newline: the tail.  The
#   recover face classifies lines in file order exactly like read_ledger
#   (a newline-terminated line is a row when it parses to a JSON object,
#   blank when whitespace-only, corrupt otherwise) and demands the crash
#   signature: every corrupt line sits after the last valid row.  Interior
#   damage (a valid row after a corrupt line) is refused rc 9 naming the
#   line - dropping a possibly committed row silently is forbidden.  A
#   torn tail is recovered in a fixed order: byte-for-byte backup sidecar
#   first, then the verbatim quarantine sidecar, then the truncate, so a
#   crash mid-recover can never lose bytes the backup does not already
#   hold.  A non-empty open tail (bytes after the last newline, whether
#   they parse or not) is uncommitted by the canon law and always
#   quarantined, so the kept prefix - up to and including the last valid
#   row's newline - is exactly the committed-row set.  A clean ledger (no
#   corrupt line, no open tail) is idempotent data: quarantined_bytes 0,
#   no sidecars, bytes hold.  Sidecar names carry a UTC stamp; an already
#   existing target refuses rc 9 rather than ever overwriting original
#   bytes.  --dry-run prints the same plan plus a bounded tail preview and
#   writes nothing.  No other face ever auto-recovers: read/state/stats/
#   append keep the loud rc 9 on damaged lines, so recovery stays an
#   explicit, named act and the seen set survives it.

import argparse
import datetime
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile

TOOL = "prm_ledger"
SCHEMA = "rocqwash-prm-ledger/1"
LEDGER_NAME = "prm-calibration-ledger.jsonl"
SELFTEST_MARK = "PRM-LEDGER-SELFTEST PASS"
SEP = "\x1f"
RECOVER_PREVIEW_CAP = 80

VERDICTS = ("admitted", "not-admitted", "pending")
RECORD_FIELDS = ("round", "rubric_ver", "domain", "pilot_n", "metrics",
                 "verdict", "actor", "batch")
CARRIER_FIELDS = ("round", "rubric_ver", "domain", "pilot_n", "metrics",
                  "verdict", "actor")

EXIT_OK = 0
EXIT_SELFTEST = 1
EXIT_USAGE = 2
EXIT_INPUT = 9


class InputError(Exception):
    """Raised on an input face this tool cannot judge; callers exit 9."""


class CorruptLedger(Exception):
    """Raised on a ledger line this tool cannot parse; callers exit 9."""


def repo_root():
    """Repository root: the parent of tools/ (this file lives in tools/)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_ledger(explicit):
    """--ledger wins, then the in-repo default under docs/."""
    if explicit:
        return explicit
    return os.path.join(repo_root(), "docs", LEDGER_NAME)


def canon(obj):
    """Canonical compact json (sorted keys) - the deterministic line text."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def fingerprint(tool, points, evidence, batch):
    """Stable content key over the four carrier fields.

    Byte-identical to the experience-bus port's fingerprint (the seen-set
    key contract); a divergence here would split the idempotence axis.
    """
    payload = SEP.join([tool, points, evidence, batch])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _check_finite(node, path):
    """Every number in the metrics object must be finite (NaN is not data)."""
    if isinstance(node, bool):
        return
    if isinstance(node, float) and not math.isfinite(node):
        raise InputError("metrics carries a non-finite number at %s" % path)
    if isinstance(node, dict):
        for key, value in node.items():
            _check_finite(value, "%s.%s" % (path, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            _check_finite(value, "%s[%d]" % (path, index))


def validate_record(rec, source):
    """Exactly the eight declared fields; every deviation is rc 9."""
    unknown = sorted(str(key) for key in rec if key not in RECORD_FIELDS)
    if unknown:
        raise InputError("round record carries unknown field(s) %s: %s"
                         % (", ".join(unknown), source))
    missing = [field for field in RECORD_FIELDS if field not in rec]
    if missing:
        raise InputError("round record lacks required field(s) %s: %s"
                         % (", ".join(missing), source))
    round_value = rec["round"]
    if (isinstance(round_value, bool)
            or not isinstance(round_value, (str, int))
            or (isinstance(round_value, str) and not round_value.strip())):
        raise InputError("round needs a non-empty string or integer, got %r"
                         % (round_value,))
    for field in ("rubric_ver", "domain", "verdict", "actor", "batch"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise InputError("round record field %s needs a non-empty "
                             "string, got %r" % (field, value))
    if rec["verdict"] not in VERDICTS:
        raise InputError("verdict must be one of %s, got %r"
                         % ("|".join(VERDICTS), rec["verdict"]))
    pilot_n = rec["pilot_n"]
    if isinstance(pilot_n, bool) or not isinstance(pilot_n, int) \
            or pilot_n < 0:
        raise InputError("pilot_n needs a non-negative integer, got %r"
                         % (pilot_n,))
    if not isinstance(rec["metrics"], dict):
        raise InputError("metrics needs a JSON object, got %r"
                         % (rec["metrics"],))
    _check_finite(rec["metrics"], "metrics")
    return rec


def load_record(path):
    """Read and validate one round record; every failure is loud."""
    if not os.path.isfile(path):
        raise InputError("round record not found: %s" % os.path.abspath(path))
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise InputError("round record unreadable or not JSON (%s): %s"
                         % (exc, os.path.abspath(path)))
    if not isinstance(data, dict):
        raise InputError("round record must hold a JSON object: %s"
                         % os.path.abspath(path))
    return validate_record(data, os.path.abspath(path))


def record_points(rec):
    """One-line English takeaway, deterministic from record content."""
    return ("round %s on domain %s under %s: pilot_n=%d verdict=%s "
            "actor=%s metrics=%s"
            % (rec["round"], rec["domain"], rec["rubric_ver"], rec["pilot_n"],
               rec["verdict"], rec["actor"], canon(rec["metrics"])))


def record_evidence(rec):
    """Evidence face: the canonical carrier record (fingerprint base)."""
    return "round-record " + canon({field: rec[field]
                                    for field in CARRIER_FIELDS})


def sanitize_token(value, cap):
    """Id-safe token: alphanumerics and -._ kept, the rest mapped to '_',
    capped, never empty."""
    text = "".join(ch if (ch.isalnum() or ch in "-._") else "_"
                   for ch in str(value))
    return text[:cap] or "x"


def round_id(rec, fp):
    """Deterministic entry id: PRM-<domain>-<round>-<fp8>.

    Content-derived, so a rerun of the same record mints the same id and
    hits the id axis, while a changed carrier (a re-verdict, a second
    provenance channel) mints a new id and lands as its own append-only row.
    """
    return "PRM-%s-%s-%s" % (sanitize_token(rec["domain"], 24),
                             sanitize_token(rec["round"], 16), fp[:8])


def read_ledger(path):
    """Parse the ledger into entry dicts; loud on damaged lines."""
    if not os.path.isfile(path):
        return None
    entries = []
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, 1):
            line = raw.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError as exc:
                raise CorruptLedger(
                    "ledger line %d is not valid JSON (%s): %s"
                    % (lineno, exc, os.path.abspath(path)))
            if not isinstance(obj, dict):
                raise CorruptLedger(
                    "ledger line %d is not a JSON object: %s"
                    % (lineno, os.path.abspath(path)))
            entries.append(obj)
    return entries


def utcnow():
    """Timezone-aware UTC now (datetime.utcnow is deprecated in 3.12+)."""
    return datetime.datetime.now(datetime.timezone.utc)


def append_record(ledger_path, rec, out):
    """Append one row for the round record, seen-set idempotent.

    The whole ledger is parsed before any write, so a damaged line exits 9
    with nothing appended (fail loud, never a partial append).  Writes go
    through open(..., "a") only: existing lines are never rewritten.
    """
    existing = read_ledger(ledger_path) or []
    seen_ids = {}
    seen_fps = {}
    for entry in existing:
        eid = entry.get("id")
        if isinstance(eid, str) and eid:
            seen_ids.setdefault(eid, entry)
        mark = entry.get("fingerprint")
        if isinstance(mark, str) and mark:
            seen_fps.setdefault(mark, entry)

    fp = fingerprint(TOOL, record_points(rec), record_evidence(rec),
                     rec["batch"])
    eid = round_id(rec, fp)
    appended = 0
    if eid in seen_ids:
        out.write("duplicate-skip id=%s axis=id ledger=%s\n"
                  % (eid, ledger_path))
    elif fp in seen_fps:
        out.write("duplicate-skip id=%s axis=fingerprint ledger=%s\n"
                  % (seen_fps[fp].get("id", "?"), ledger_path))
    else:
        entry = {
            "schema": SCHEMA,
            "id": eid,
            "ts": utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "tool": TOOL,
            "round": rec["round"],
            "rubric_ver": rec["rubric_ver"],
            "domain": rec["domain"],
            "pilot_n": rec["pilot_n"],
            "metrics": rec["metrics"],
            "verdict": rec["verdict"],
            "actor": rec["actor"],
            "batch": rec["batch"],
            "fingerprint": fp,
        }
        parent = os.path.dirname(os.path.abspath(ledger_path))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(ledger_path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(canon(entry) + "\n")
        out.write("appended id=%s ledger=%s\n" % (eid, ledger_path))
        appended = 1
    out.write("[PRM-LEDGER] domain=%s round=%s verdict=%s actor=%s "
              "appended=%d ledger=%s\n"
              % (rec["domain"], rec["round"], rec["verdict"], rec["actor"],
                 appended, ledger_path))
    return EXIT_OK


def read_face(ledger_path, domain, out):
    """Print matching rows, one compact json per line; zero match is data."""
    entries = read_ledger(ledger_path)
    if entries is None:
        raise InputError("ledger not found: %s" % os.path.abspath(ledger_path))
    picked = [entry for entry in entries
              if not domain or entry.get("domain") == domain]
    for entry in picked:
        out.write(canon(entry) + "\n")
    out.stderr.write("read: %d/%d entries matched%s (ledger=%s)\n"
                     % (len(picked), len(entries),
                        " domain=%s" % domain if domain else "",
                        ledger_path))
    return EXIT_OK


def state_face(ledger_path, domain, out):
    """Report {domain, admission_state, last_round} for one domain.

    admission_state is the verdict of the last matching row in file order
    (recording order is the ledger's time axis; a same-round re-verdict
    resolves to the later recording).  A domain with no recorded rounds
    exits 9: an unrecorded state is never invented.
    """
    entries = read_ledger(ledger_path)
    if entries is None:
        raise InputError("ledger not found: %s" % os.path.abspath(ledger_path))
    matches = [(ordinal, entry) for ordinal, entry in enumerate(entries, 1)
               if entry.get("domain") == domain]
    if not matches:
        raise InputError("no rounds recorded for domain %r in %s"
                         % (domain, os.path.abspath(ledger_path)))
    ordinal, last = matches[-1]
    verdict = last.get("verdict")
    if verdict not in VERDICTS:
        raise CorruptLedger(
            "ledger entry %d carries verdict %r outside %s"
            % (ordinal, verdict, "|".join(VERDICTS)))
    face = {
        "domain": domain,
        "admission_state": verdict,
        "last_round": last.get("round"),
    }
    out.write(canon(face) + "\n")
    return EXIT_OK


def stats_face(ledger_path, domain, out):
    """Fold the domain-routing state into one canonical aggregate line.

    Applies the state face's law to every domain at once: each entry's
    admission_state is the verdict of its last matching row in file order
    (a same-round re-verdict resolves to the later recording), and the
    whole aggregate ships as one canon() sorted-key line {domains: {D:
    {admission_state, first_row, last_round, last_row, rounds, tallies}},
    rows, total_domains}.  An existing-but-empty ledger is data (rc 0 with
    the empty map, the route --rows empty-batch law); an absent ledger
    exits 9 like read/state.  --domain narrows the fold to one domain and
    zero matches exit 9 (an unrecorded state is never invented).  A
    counted row whose verdict is outside the vocabulary is CorruptLedger
    rc 9 no matter its position (fail loud, never a silent bucket), as is
    a counted row without a usable domain.  The fold never writes.
    """
    entries = read_ledger(ledger_path)
    if entries is None:
        raise InputError("ledger not found: %s" % os.path.abspath(ledger_path))
    domains = {}
    rows = 0
    for ordinal, entry in enumerate(entries, 1):
        if domain and entry.get("domain") != domain:
            continue
        verdict = entry.get("verdict")
        if verdict not in VERDICTS:
            raise CorruptLedger(
                "ledger entry %d carries verdict %r outside %s"
                % (ordinal, verdict, "|".join(VERDICTS)))
        name = entry.get("domain")
        if not isinstance(name, str) or not name.strip():
            raise CorruptLedger(
                "ledger entry %d carries domain %r outside the record shape"
                % (ordinal, name))
        rows += 1
        face = domains.get(name)
        if face is None:
            domains[name] = {
                "admission_state": verdict,
                "first_row": ordinal,
                "last_round": entry.get("round"),
                "last_row": ordinal,
                "rounds": 1,
                "tallies": dict.fromkeys(VERDICTS, 0),
            }
        else:
            face["admission_state"] = verdict
            face["last_round"] = entry.get("round")
            face["last_row"] = ordinal
            face["rounds"] += 1
        domains[name]["tallies"][verdict] += 1
    if domain and not rows:
        raise InputError("no rounds recorded for domain %r in %s"
                         % (domain, os.path.abspath(ledger_path)))
    out.write(canon({"domains": domains, "rows": rows,
                     "total_domains": len(domains)}) + "\n")
    out.stderr.write("stats: %d/%d rows counted over %d domain(s)%s "
                     "(ledger=%s)\n"
                     % (rows, len(entries), len(domains),
                        " domain=%s" % domain if domain else "",
                        ledger_path))
    return EXIT_OK


def classify_ledger_bytes(data):
    """Classify raw ledger bytes for the recover face.

    Lines are classified in file order exactly like read_ledger: a
    newline-terminated line is a row when it parses to a JSON object,
    blank when whitespace-only, corrupt otherwise.  A non-empty open tail
    (bytes after the last newline, whether they parse or not) is
    uncommitted by the canon(entry)+"\\n" law and always belongs to the
    torn tail, so the kept prefix - up to and including the last valid
    row's newline - is exactly the committed-row set.  Returns a dict:
    kept_rows, kept_prefix_len, first_corrupt (line number or None),
    last_valid_lineno, tail_bytes, clean (no corrupt line and no open
    tail).
    """
    parts = data.split(b"\n")
    lines, tail = parts[:-1], parts[-1]
    offset = 0
    kept_rows = 0
    kept_prefix_len = 0
    last_valid_lineno = 0
    first_corrupt = None
    for lineno, raw in enumerate(lines, 1):
        offset += len(raw) + 1
        try:
            text = raw.decode("utf-8").strip()
        except UnicodeDecodeError:
            text = None
        if text == "":
            continue
        try:
            obj = json.loads(text)
        except (TypeError, ValueError):
            obj = None
        if isinstance(obj, dict):
            kept_rows += 1
            kept_prefix_len = offset
            last_valid_lineno = lineno
        elif first_corrupt is None:
            first_corrupt = lineno
    return {
        "kept_rows": kept_rows,
        "kept_prefix_len": kept_prefix_len,
        "first_corrupt": first_corrupt,
        "last_valid_lineno": last_valid_lineno,
        "tail_bytes": data[kept_prefix_len:],
        "clean": first_corrupt is None and not tail,
    }


def recover_face(ledger_path, dry_run, out):
    """Torn-tail crash recovery: backup, quarantine, truncate.

    Interior damage (a valid row after a corrupt line) is refused rc 9
    naming the line: it is not a crash signature, and dropping a possibly
    committed row silently is forbidden.  A clean ledger is idempotent
    data: the plan line reports quarantined_bytes 0 and nothing is
    written.  A torn tail is recovered in a fixed order - byte-for-byte
    backup sidecar, verbatim quarantine sidecar, then the truncate - so a
    crash mid-recover can never lose bytes the backup does not already
    hold.  --dry-run prints the same plan plus a bounded tail preview and
    writes nothing.  An already existing sidecar target refuses rc 9
    rather than ever overwriting original bytes.
    """
    if not os.path.isfile(ledger_path):
        raise InputError("ledger not found: %s" % os.path.abspath(ledger_path))
    with open(ledger_path, "rb") as handle:
        data = handle.read()
    info = classify_ledger_bytes(data)
    if (info["first_corrupt"] is not None
            and info["first_corrupt"] < info["last_valid_lineno"]):
        raise CorruptLedger(
            "ledger line %d is corrupt before valid row %d; interior "
            "damage is not a crash signature, recover refuses (%s)"
            % (info["first_corrupt"], info["last_valid_lineno"],
               os.path.abspath(ledger_path)))
    if info["clean"]:
        out.write(canon({"action": "recover", "backup": "",
                         "kept_rows": info["kept_rows"], "quarantine": "",
                         "quarantined_bytes": 0}) + "\n")
        out.stderr.write("recover: ledger clean, nothing to do "
                         "(ledger=%s)\n" % ledger_path)
        return EXIT_OK
    tail = info["tail_bytes"]
    stamp = utcnow().strftime("%Y%m%dT%H%M%SZ")
    backup_path = "%s.prerecover-%s.bak" % (ledger_path, stamp)
    quarantine_path = "%s.quarantine-%s.txt" % (ledger_path, stamp)
    plan = {
        "action": "recover",
        "backup": backup_path,
        "kept_rows": info["kept_rows"],
        "quarantine": quarantine_path,
        "quarantined_bytes": len(tail),
    }
    if dry_run:
        out.write(canon(plan) + "\n")
        out.stderr.write("recover: dry-run, nothing written; tail preview "
                         "(first %d of %d byte(s)): %r\n"
                         % (min(len(tail), RECOVER_PREVIEW_CAP), len(tail),
                            tail[:RECOVER_PREVIEW_CAP]))
        return EXIT_OK
    for target in (backup_path, quarantine_path):
        if os.path.lexists(target):
            raise InputError("recover sidecar already exists, refusing to "
                             "overwrite original bytes: %s" % target)
    with open(backup_path, "wb") as handle:
        handle.write(data)
    with open(quarantine_path, "wb") as handle:
        handle.write(tail)
    with open(ledger_path, "r+b") as handle:
        handle.truncate(info["kept_prefix_len"])
    out.write(canon(plan) + "\n")
    out.stderr.write("recover: kept %d committed row(s), quarantined %d "
                     "byte(s) (ledger=%s)\n"
                     % (info["kept_rows"], len(tail), ledger_path))
    return EXIT_OK


def run(args, out):
    """Command body split out for the selftest's in-process vectors."""
    ledger_path = resolve_ledger(args.ledger)
    if args.append:
        rec = load_record(args.append)
        return append_record(ledger_path, rec, out)
    if args.read:
        return read_face(ledger_path, args.domain, out)
    if args.stats:
        return stats_face(ledger_path, args.domain, out)
    if args.recover:
        return recover_face(ledger_path, args.dry_run, out)
    return state_face(ledger_path, args.domain, out)


class Streams:
    """stdout/stderr indirection so the selftest can capture in-process."""

    def __init__(self, stdout=None, stderr=None):
        self.stdout = stdout if stdout is not None else sys.stdout
        self.stderr = stderr if stderr is not None else sys.stderr

    def write(self, text):
        self.stdout.write(text)


def _selftest_vector(argv):
    """Run one CLI vector in-process; returns (rc, stdout text, stderr text).

    Vectors go through main() (the exp_port _run discipline), so the usage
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


def selftest():
    """Temporary-fixture vectors; prints SELFTEST PASS, exits 0 on green."""
    fails = []
    tmp = tempfile.mkdtemp(prefix="prm_ledger_selftest_")
    try:
        work = os.path.join(tmp, "work")
        os.makedirs(work, exist_ok=True)
        ledger = os.path.join(work, "prm-calibration-ledger.jsonl")
        rec = {
            "round": "R1", "rubric_ver": "R-PRM-1.2", "domain": "repair",
            "pilot_n": 12,
            "metrics": {"agreement": 0.83, "false_green": 0.0,
                        "false_cut": 0.08, "refusal_rate": 0.09},
            "verdict": "admitted", "actor": "seat-alpha",
            "batch": "prm-wave-a",
        }
        rec_path = os.path.join(work, "round_r1_repair.json")
        _write_json(rec_path, rec)
        argv1 = ["--append", rec_path, "--ledger", ledger]

        # V1 happy path: one row appended, actor carried verbatim (law one).
        rc, out, _ = _selftest_vector(argv1)
        if rc != 0 or out.count("appended id=") != 1:
            fails.append("V1 should append 1 row rc=0 (rc=%d out=%r)"
                         % (rc, out))
        with open(ledger, "r", encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        if len(rows) != 1:
            fails.append("V1 ledger should hold 1 row, has %d" % len(rows))
        else:
            row = rows[0]
            if row.get("schema") != SCHEMA:
                fails.append("V1 schema field wrong: %r" % row.get("schema"))
            if row.get("actor") != "seat-alpha":
                fails.append("V1 actor not carried verbatim: %r" % row)
            if (row.get("verdict"), row.get("domain"),
                    row.get("pilot_n")) != ("admitted", "repair", 12):
                fails.append("V1 round fields not persisted: %r" % row)
            if not str(row.get("id", "")).startswith("PRM-repair-R1-"):
                fails.append("V1 id shape wrong: %r" % row.get("id"))
            if not row.get("fingerprint"):
                fails.append("V1 fingerprint missing: %r" % row)

        # V2 rerun idempotence: zero new rows, bytes hold.
        before = open(ledger, "rb").read()
        rc, out, _ = _selftest_vector(argv1)
        if rc != 0 or out.count("duplicate-skip id=") != 1 \
                or "axis=id" not in out:
            fails.append("V2 rerun should duplicate-skip axis=id rc=0 "
                         "(rc=%d out=%r)" % (rc, out))
        if open(ledger, "rb").read() != before:
            fails.append("V2 ledger bytes changed on rerun")

        # V3 fingerprint axis: a pre-seeded foreign id carrying the same
        # content fingerprint skips on the fingerprint axis, bytes hold.
        fp = fingerprint(TOOL, record_points(rec), record_evidence(rec),
                         rec["batch"])
        fp_ledger = os.path.join(work, "fp-ledger.jsonl")
        with open(fp_ledger, "w", encoding="utf-8") as handle:
            handle.write(canon({"schema": SCHEMA, "id": "FOREIGN-1",
                                "fingerprint": fp}) + "\n")
        rc, out, _ = _selftest_vector(
            ["--append", rec_path, "--ledger", fp_ledger])
        if rc != 0 or "axis=fingerprint" not in out or "FOREIGN-1" not in out:
            fails.append("V3 should skip axis=fingerprint naming FOREIGN-1 "
                         "(rc=%d out=%r)" % (rc, out))
        with open(fp_ledger, "r", encoding="utf-8") as handle:
            if sum(1 for line in handle if line.strip()) != 1:
                fails.append("V3 fingerprint-axis skip must not append")

        # V4 read filter: --domain narrows; zero match is data, rc 0.
        rec2 = dict(rec)
        rec2.update({"domain": "probe", "verdict": "pending",
                     "actor": "seat-beta", "pilot_n": 7,
                     "metrics": {"agreement": 0.5}})
        rec2_path = os.path.join(work, "round_r1_probe.json")
        _write_json(rec2_path, rec2)
        rc, _, _ = _selftest_vector(
            ["--append", rec2_path, "--ledger", ledger])
        if rc != 0:
            fails.append("V4 second append should rc=0 (rc=%d)" % rc)
        rc, out, err = _selftest_vector(["--read", "--ledger", ledger])
        if rc != 0 or out.count("\n") != 2 or "2/2" not in err:
            fails.append("V4 read-all should list 2 rows (rc=%d out=%r "
                         "err=%r)" % (rc, out, err))
        rc, out, err = _selftest_vector(
            ["--read", "--domain", "repair", "--ledger", ledger])
        if rc != 0 or out.count("\n") != 1 or "seat-alpha" not in out \
                or "1/2" not in err:
            fails.append("V4 --domain repair should list 1 row (rc=%d "
                         "out=%r err=%r)" % (rc, out, err))
        rc, out, err = _selftest_vector(
            ["--read", "--domain", "no-such", "--ledger", ledger])
        if rc != 0 or out.strip() != "" or "0/2" not in err:
            fails.append("V4 zero match should stay rc=0 with no rows "
                         "(rc=%d out=%r err=%r)" % (rc, out, err))

        # V5 state face: the latest recorded verdict wins, per domain.
        rc, out, _ = _selftest_vector(
            ["--state", "--domain", "repair", "--ledger", ledger])
        face = None
        try:
            face = json.loads(out)
        except ValueError:
            pass
        if rc != 0 or face != {"domain": "repair",
                               "admission_state": "admitted",
                               "last_round": "R1"}:
            fails.append("V5 state face wrong (rc=%d out=%r)" % (rc, out))
        rec3 = dict(rec)
        rec3.update({"round": "R2", "verdict": "not-admitted",
                     "actor": "seat-gamma",
                     "metrics": {"agreement": 0.61, "false_green": 0.0}})
        rec3_path = os.path.join(work, "round_r2_repair.json")
        _write_json(rec3_path, rec3)
        rc, _, _ = _selftest_vector(
            ["--append", rec3_path, "--ledger", ledger])
        if rc != 0:
            fails.append("V5 R2 append should rc=0 (rc=%d)" % rc)
        rec4 = dict(rec3)
        rec4.update({"verdict": "admitted", "actor": "seat-delta",
                     "metrics": {"agreement": 0.74, "false_green": 0.0}})
        rec4_path = os.path.join(work, "round_r2_repair_rev2.json")
        _write_json(rec4_path, rec4)
        rc, _, _ = _selftest_vector(
            ["--append", rec4_path, "--ledger", ledger])
        if rc != 0:
            fails.append("V5 R2 re-verdict append should rc=0 (rc=%d)" % rc)
        rc, out, _ = _selftest_vector(
            ["--state", "--domain", "repair", "--ledger", ledger])
        face = None
        try:
            face = json.loads(out)
        except ValueError:
            pass
        if rc != 0 or face != {"domain": "repair",
                               "admission_state": "admitted",
                               "last_round": "R2"}:
            fails.append("V5 state after R2/re-verdict wrong (rc=%d "
                         "out=%r)" % (rc, out))

        # V6 corrupt record: rc 9, and no ledger is created.
        bad_rec = os.path.join(work, "bad_record.json")
        with open(bad_rec, "w", encoding="utf-8") as handle:
            handle.write("not-json{")
        fresh = os.path.join(work, "fresh", "prm.jsonl")
        rc, _, _ = _selftest_vector(
            ["--append", bad_rec, "--ledger", fresh])
        if rc != EXIT_INPUT or os.path.exists(fresh):
            fails.append("V6 corrupt record should rc=9 and create nothing "
                         "(rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--append", os.path.join(work, "absent.json"), "--ledger",
             fresh])
        if rc != EXIT_INPUT or os.path.exists(fresh):
            fails.append("V6 missing record should rc=9 and create nothing "
                         "(rc=%d)" % rc)

        # V7 invalid record fields: each shape rc 9, nothing appended.
        rows_before = sum(1 for line in open(ledger, encoding="utf-8")
                          if line.strip())
        bad_shapes = [
            ("bad_verdict", dict(rec, verdict="maybe")),
            ("missing_actor", {key: value for key, value in rec.items()
                               if key != "actor"}),
            ("blank_actor", dict(rec, actor="  ")),
            ("unknown_key", dict(rec, extra=1)),
            ("string_pilot_n", dict(rec, pilot_n="12")),
            ("bool_pilot_n", dict(rec, pilot_n=True)),
            ("list_metrics", dict(rec, metrics=[1, 2])),
            ("null_round", dict(rec, round=None)),
        ]
        for name, shape in bad_shapes:
            path_i = os.path.join(work, "bad_%s.json" % name)
            _write_json(path_i, shape)
            rc, _, _ = _selftest_vector(
                ["--append", path_i, "--ledger", ledger])
            if rc != EXIT_INPUT:
                fails.append("V7 %s should rc=9 (rc=%d)" % (name, rc))
        nan_path = os.path.join(work, "bad_nan_metric.json")
        with open(nan_path, "w", encoding="utf-8") as handle:
            handle.write('{"round":"R1","rubric_ver":"R-PRM-1.2",'
                         '"domain":"repair","pilot_n":1,'
                         '"metrics":{"agreement":NaN},'
                         '"verdict":"admitted","actor":"a","batch":"b"}')
        rc, _, _ = _selftest_vector(["--append", nan_path, "--ledger",
                                     ledger])
        if rc != EXIT_INPUT:
            fails.append("V7 nan_metric should rc=9 (rc=%d)" % rc)
        rows_after = sum(1 for line in open(ledger, encoding="utf-8")
                         if line.strip())
        if rows_after != rows_before:
            fails.append("V7 rejected records must not append rows")

        # V8 corrupt ledger: append/read/state all rc 9, bytes hold.
        bad_ledger = os.path.join(work, "bad", "prm.jsonl")
        os.makedirs(os.path.dirname(bad_ledger), exist_ok=True)
        with open(bad_ledger, "w", encoding="utf-8") as handle:
            handle.write('{"id": "ok-1", "domain": "repair"}\nnot-json{\n')
        size_before = open(bad_ledger, "rb").read()
        rc, _, _ = _selftest_vector(
            ["--append", rec_path, "--ledger", bad_ledger])
        if rc != EXIT_INPUT:
            fails.append("V8 corrupt-ledger append should rc=9 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(["--read", "--ledger", bad_ledger])
        if rc != EXIT_INPUT:
            fails.append("V8 corrupt-ledger read should rc=9 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--state", "--domain", "repair", "--ledger", bad_ledger])
        if rc != EXIT_INPUT:
            fails.append("V8 corrupt-ledger state should rc=9 (rc=%d)" % rc)
        if open(bad_ledger, "rb").read() != size_before:
            fails.append("V8 corrupt-ledger append wrote bytes")

        # V9 append-only: a pre-existing row survives byte-identically.
        pre_ledger = os.path.join(work, "pre-ledger.jsonl")
        with open(pre_ledger, "w", encoding="utf-8") as handle:
            handle.write('{"schema": "rocqwash-prm-ledger/1", '
                         '"id": "PRE-1"}\n')
        pre_head = open(pre_ledger, "rb").read()
        rc, _, _ = _selftest_vector(
            ["--append", rec_path, "--ledger", pre_ledger])
        grown = open(pre_ledger, "rb").read()
        if rc != 0 or not grown.startswith(pre_head):
            fails.append("V9 append-only prefix broken (rc=%d)" % rc)

        # V10 absent ledger: read/state exit 9 loud; append creates the tree.
        absent = os.path.join(work, "absent-dir", "prm.jsonl")
        rc, _, _ = _selftest_vector(["--read", "--ledger", absent])
        if rc != EXIT_INPUT:
            fails.append("V10 absent-ledger read should rc=9 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--state", "--domain", "repair", "--ledger", absent])
        if rc != EXIT_INPUT:
            fails.append("V10 absent-ledger state should rc=9 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--append", rec_path, "--ledger", absent])
        if rc != 0 or not os.path.isfile(absent):
            fails.append("V10 append should create nested dirs (rc=%d)" % rc)

        # V11 usage face: conflicting or missing actions are rc 2.
        rc, _, _ = _selftest_vector(["--state", "--ledger", ledger])
        if rc != EXIT_USAGE:
            fails.append("V11 --state without --domain should rc=2 (rc=%d)"
                         % rc)
        rc, _, _ = _selftest_vector(
            ["--read", "--state", "--ledger", ledger])
        if rc != EXIT_USAGE:
            fails.append("V11 conflicting actions should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(["--ledger", ledger])
        if rc != EXIT_USAGE:
            fails.append("V11 no action should rc=2 (rc=%d)" % rc)

        # W1 (V12) stats aggregate: tallies/first/last/state exact over the
        # shared fixture ledger and over a wide interleaved fixture (the
        # interleaving is what makes the first/last row ordinals bite).
        rc, out, _ = _selftest_vector(["--stats", "--ledger", ledger])
        got = None
        try:
            got = json.loads(out)
        except ValueError:
            pass
        expected_shared = {
            "domains": {
                "probe": {"admission_state": "pending", "first_row": 2,
                          "last_round": "R1", "last_row": 2, "rounds": 1,
                          "tallies": {"admitted": 0, "not-admitted": 0,
                                      "pending": 1}},
                "repair": {"admission_state": "admitted", "first_row": 1,
                           "last_round": "R2", "last_row": 4, "rounds": 3,
                           "tallies": {"admitted": 2, "not-admitted": 1,
                                       "pending": 0}},
            },
            "rows": 4,
            "total_domains": 2,
        }
        if rc != 0 or got != expected_shared:
            fails.append("W1 shared-ledger aggregate inexact (rc=%d out=%r)"
                         % (rc, out))
        stats_ledger = os.path.join(work, "stats-ledger.jsonl")
        wide = [
            ("beta", "R1", "admitted"),       # 1
            ("alpha", "R1", "pending"),       # 2
            ("gamma", "R1", "not-admitted"),  # 3
            ("alpha", "R2", "admitted"),      # 4 re-verdict over row 2
            ("beta", "R2", "not-admitted"),   # 5 re-verdict over row 1
            ("delta", "R3", "admitted"),      # 6
            ("gamma", "R2", "pending"),       # 7 re-verdict over row 3
            ("alpha", "R3", "not-admitted"),  # 8 re-verdict over row 4
        ]
        with open(stats_ledger, "w", encoding="utf-8") as handle:
            for ordinal, (name, rnd, verdict) in enumerate(wide, 1):
                handle.write(canon({"schema": SCHEMA, "id": "W-%d" % ordinal,
                                    "domain": name, "round": rnd,
                                    "verdict": verdict}) + "\n")
        rc, out, _ = _selftest_vector(["--stats", "--ledger", stats_ledger])
        got = None
        try:
            got = json.loads(out)
        except ValueError:
            pass
        expected_wide = {
            "domains": {
                "alpha": {"admission_state": "not-admitted", "first_row": 2,
                          "last_round": "R3", "last_row": 8, "rounds": 3,
                          "tallies": {"admitted": 1, "not-admitted": 1,
                                      "pending": 1}},
                "beta": {"admission_state": "not-admitted", "first_row": 1,
                         "last_round": "R2", "last_row": 5, "rounds": 2,
                         "tallies": {"admitted": 1, "not-admitted": 1,
                                     "pending": 0}},
                "delta": {"admission_state": "admitted", "first_row": 6,
                          "last_round": "R3", "last_row": 6, "rounds": 1,
                          "tallies": {"admitted": 1, "not-admitted": 0,
                                      "pending": 0}},
                "gamma": {"admission_state": "pending", "first_row": 3,
                          "last_round": "R2", "last_row": 7, "rounds": 2,
                          "tallies": {"admitted": 0, "not-admitted": 1,
                                      "pending": 1}},
            },
            "rows": 8,
            "total_domains": 4,
        }
        if rc != 0 or got != expected_wide:
            fails.append("W1 wide-fixture aggregate inexact (rc=%d out=%r)"
                         % (rc, out))

        # W2 (V13) cross-face pin: every stats domain's admission_state and
        # last_round must equal its --state answer (the two faces cannot
        # drift apart structurally).
        rc, out, _ = _selftest_vector(["--stats", "--ledger", stats_ledger])
        agg = {}
        try:
            agg = json.loads(out)
        except ValueError:
            pass
        if rc != 0 or agg.get("total_domains") != 4:
            fails.append("W2 wide stats should rc=0 over 4 domains (rc=%d "
                         "out=%r)" % (rc, out))
        for name in sorted(agg.get("domains", {})):
            rc_s, out_s, _ = _selftest_vector(
                ["--state", "--domain", name, "--ledger", stats_ledger])
            face_s = None
            try:
                face_s = json.loads(out_s)
            except ValueError:
                pass
            face_w = agg["domains"][name]
            if (rc_s != 0 or face_s is None
                    or face_s.get("domain") != name
                    or face_s.get("admission_state")
                    != face_w.get("admission_state")
                    or face_s.get("last_round")
                    != face_w.get("last_round")):
                fails.append("W2 cross-face pin red for domain %s "
                             "(stats=%r state=%r rc=%d)"
                             % (name, face_w, face_s, rc_s))

        # W3 (V14) --domain narrows the fold; a zero match keeps state's law.
        rc, out, _ = _selftest_vector(
            ["--stats", "--domain", "alpha", "--ledger", stats_ledger])
        got = None
        try:
            got = json.loads(out)
        except ValueError:
            pass
        expected_alpha = {
            "domains": {"alpha": expected_wide["domains"]["alpha"]},
            "rows": 3,
            "total_domains": 1,
        }
        if rc != 0 or got != expected_alpha:
            fails.append("W3 narrowed aggregate inexact (rc=%d out=%r)"
                         % (rc, out))
        rc, _, err = _selftest_vector(
            ["--stats", "--domain", "no-such", "--ledger", stats_ledger])
        if rc != EXIT_INPUT or "no rounds recorded for domain" not in err:
            fails.append("W3 zero-match --domain should rc=9 loud (rc=%d "
                         "err=%r)" % (rc, err))

        # W4 (V15) canon face: exactly one sorted-key line; bytes hold.
        before = open(stats_ledger, "rb").read()
        rc, out, _ = _selftest_vector(["--stats", "--ledger", stats_ledger])
        one_line = out.count("\n") == 1 and out.endswith("\n")
        canonical = False
        if one_line:
            try:
                canonical = canon(json.loads(out)) == out[:-1]
            except ValueError:
                canonical = False
        if rc != 0 or not one_line or not canonical:
            fails.append("W4 stats output should be one canon line (rc=%d "
                         "out=%r)" % (rc, out))
        if open(stats_ledger, "rb").read() != before:
            fails.append("W4 stats must not rewrite the ledger")

        # W5 (V16) rerun determinism: same ledger bytes, identical output.
        runs = []
        for _ in range(3):
            rc_r, out_r, _ = _selftest_vector(
                ["--stats", "--ledger", stats_ledger])
            runs.append((rc_r, out_r))
        if any(rc_r != 0 for rc_r, _ in runs) or len(set(runs)) != 1:
            fails.append("W5 stats reruns should be byte-identical rc=0 "
                         "(runs=%r)" % (runs,))

        # W6 (V17) a corrupt verdict anywhere in the counted rows is rc 9
        # loud (not just the last row); ledger bytes hold.
        mid_ledger = os.path.join(work, "stats-mid-corrupt.jsonl")
        with open(mid_ledger, "w", encoding="utf-8") as handle:
            handle.write(canon({"id": "W6-1", "domain": "alpha",
                                "round": "R1",
                                "verdict": "admitted"}) + "\n")
            handle.write(canon({"id": "W6-2", "domain": "alpha",
                                "round": "R2",
                                "verdict": "maybe"}) + "\n")
            handle.write(canon({"id": "W6-3", "domain": "alpha",
                                "round": "R3",
                                "verdict": "pending"}) + "\n")
        mid_before = open(mid_ledger, "rb").read()
        rc, _, err = _selftest_vector(["--stats", "--ledger", mid_ledger])
        if rc != EXIT_INPUT or "entry 2" not in err or "maybe" not in err:
            fails.append("W6 middle-row corrupt verdict should rc=9 naming "
                         "entry 2 (rc=%d err=%r)" % (rc, err))
        if open(mid_ledger, "rb").read() != mid_before:
            fails.append("W6 corrupt-verdict stats must not write")
        noverdict_ledger = os.path.join(work, "stats-no-verdict.jsonl")
        with open(noverdict_ledger, "w", encoding="utf-8") as handle:
            handle.write(canon({"id": "W6-4", "domain": "alpha",
                                "round": "R1"}) + "\n")
        rc, _, _ = _selftest_vector(["--stats", "--ledger",
                                     noverdict_ledger])
        if rc != EXIT_INPUT:
            fails.append("W6 verdict-less row should rc=9 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(["--stats", "--ledger", bad_ledger])
        if rc != EXIT_INPUT:
            fails.append("W6 non-JSON ledger line should rc=9 (rc=%d)" % rc)

        # W7 (V18) usage face: --stats conflicts and --selftest --stats rc 2.
        rc, _, _ = _selftest_vector(
            ["--stats", "--read", "--ledger", stats_ledger])
        if rc != EXIT_USAGE:
            fails.append("W7 --stats --read should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--stats", "--state", "--domain", "alpha", "--ledger",
             stats_ledger])
        if rc != EXIT_USAGE:
            fails.append("W7 --stats --state should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--stats", "--append", rec_path, "--ledger", stats_ledger])
        if rc != EXIT_USAGE:
            fails.append("W7 --stats --append should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(["--selftest", "--stats"])
        if rc != EXIT_USAGE:
            fails.append("W7 --selftest --stats should rc=2 (rc=%d)" % rc)

        # W8 (V19) an existing-but-empty ledger is data (rc 0, empty map);
        # an absent ledger exits 9 like read/state.
        empty_ledger = os.path.join(work, "stats-empty.jsonl")
        open(empty_ledger, "w", encoding="utf-8").close()
        rc, out, _ = _selftest_vector(["--stats", "--ledger", empty_ledger])
        if rc != 0 or out != canon({"domains": {}, "rows": 0,
                                    "total_domains": 0}) + "\n":
            fails.append("W8 empty-ledger stats should rc=0 with the empty "
                         "canon map (rc=%d out=%r)" % (rc, out))
        rc, _, _ = _selftest_vector(
            ["--stats", "--ledger", os.path.join(work, "stats-absent.jsonl")])
        if rc != EXIT_INPUT:
            fails.append("W8 absent-ledger stats should rc=9 (rc=%d)" % rc)

        def _sidecars(name):
            return sorted(item for item in os.listdir(work)
                          if item.startswith(name + ".")
                          and (".prerecover-" in item
                               or ".quarantine-" in item))

        def _plan(out_text):
            got_plan = None
            try:
                got_plan = json.loads(out_text)
            except ValueError:
                pass
            return got_plan if isinstance(got_plan, dict) else None

        # R1 torn-tail recovery: rc 0, ledger truncates to the committed
        # prefix, backup equals pre-recover bytes, quarantine holds the
        # torn bytes verbatim, --read lists the kept rows.
        r_ledger = os.path.join(work, "recover-torn.jsonl")
        r_rows = [canon({"schema": SCHEMA, "id": "R1-%d" % ordinal,
                         "domain": "repair", "round": "R1",
                         "verdict": "admitted"}) for ordinal in (1, 2)]
        r_prefix = ("".join(row + "\n" for row in r_rows)).encode("utf-8")
        torn = b'{"id": "torn-3", "dom'
        with open(r_ledger, "wb") as handle:
            handle.write(r_prefix + torn)
        r1_pre = open(r_ledger, "rb").read()
        rc, out, _ = _selftest_vector(["--recover", "--ledger", r_ledger])
        plan = _plan(out)
        if rc != 0 or out.count("\n") != 1 or plan is None \
                or plan.get("action") != "recover" \
                or plan.get("kept_rows") != 2 \
                or plan.get("quarantined_bytes") != len(torn) \
                or not plan.get("backup") or not plan.get("quarantine"):
            fails.append("R1 recover plan line wrong (rc=%d out=%r)"
                         % (rc, out))
        if open(r_ledger, "rb").read() != r_prefix:
            fails.append("R1 ledger should truncate to the committed prefix")
        if plan and os.path.isfile(plan.get("backup", "")):
            if open(plan["backup"], "rb").read() != r1_pre:
                fails.append("R1 backup should equal pre-recover bytes")
        else:
            fails.append("R1 backup sidecar missing (out=%r)" % out)
        if plan and os.path.isfile(plan.get("quarantine", "")):
            if open(plan["quarantine"], "rb").read() != torn:
                fails.append("R1 quarantine should hold torn bytes verbatim")
        else:
            fails.append("R1 quarantine sidecar missing (out=%r)" % out)
        rc, out, err = _selftest_vector(["--read", "--ledger", r_ledger])
        if rc != 0 or out.count("\n") != 2 or "R1-2" not in out \
                or "2/2" not in err:
            fails.append("R1 --read should list the 2 kept rows (rc=%d "
                         "out=%r err=%r)" % (rc, out, err))

        # R2 clean rerun: quarantined_bytes 0, no new sidecars, bytes hold.
        r2_sidecars = _sidecars("recover-torn.jsonl")
        r2_bytes = open(r_ledger, "rb").read()
        rc, out, _ = _selftest_vector(["--recover", "--ledger", r_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("quarantined_bytes") != 0:
            fails.append("R2 clean rerun should rc=0 quarantined_bytes=0 "
                         "(rc=%d out=%r)" % (rc, out))
        if _sidecars("recover-torn.jsonl") != r2_sidecars:
            fails.append("R2 clean rerun must not create sidecars")
        if open(r_ledger, "rb").read() != r2_bytes:
            fails.append("R2 clean rerun must hold ledger bytes")

        # R3 interior damage: rc 9 naming the line, file and sidecars
        # untouched.
        r3_ledger = os.path.join(work, "recover-interior.jsonl")
        with open(r3_ledger, "w", encoding="utf-8") as handle:
            handle.write(canon({"id": "R3-1", "domain": "repair"}) + "\n")
            handle.write("not-json{\n")
            handle.write(canon({"id": "R3-2", "domain": "repair"}) + "\n")
        r3_bytes = open(r3_ledger, "rb").read()
        rc, _, err = _selftest_vector(["--recover", "--ledger", r3_ledger])
        if rc != EXIT_INPUT or "line 2" not in err:
            fails.append("R3 interior damage should rc=9 naming line 2 "
                         "(rc=%d err=%r)" % (rc, err))
        if open(r3_ledger, "rb").read() != r3_bytes:
            fails.append("R3 refuse must leave the ledger untouched")
        if _sidecars("recover-interior.jsonl"):
            fails.append("R3 refuse must not create sidecars")

        # R4 dry-run: same plan plus bounded preview, zero writes.
        r4_ledger = os.path.join(work, "recover-dryrun.jsonl")
        r4_tail = b'{"torn": tru'
        with open(r4_ledger, "wb") as handle:
            handle.write(r_prefix + r4_tail)
        r4_bytes = open(r4_ledger, "rb").read()
        rc, out, err = _selftest_vector(
            ["--recover", "--dry-run", "--ledger", r4_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("kept_rows") != 2 \
                or plan.get("quarantined_bytes") != len(r4_tail) \
                or not plan.get("backup") or not plan.get("quarantine"):
            fails.append("R4 dry-run plan wrong (rc=%d out=%r)" % (rc, out))
        if "preview" not in err:
            fails.append("R4 dry-run should print a bounded preview "
                         "(err=%r)" % err)
        if open(r4_ledger, "rb").read() != r4_bytes:
            fails.append("R4 dry-run must not write the ledger")
        if _sidecars("recover-dryrun.jsonl"):
            fails.append("R4 dry-run must not create sidecars")

        # R5 closed loop: append -> tear the tail -> recover -> re-append
        # the same record duplicate-skips, proving the seen set survived.
        r5_ledger = os.path.join(work, "recover-loop.jsonl")
        rec5_path = os.path.join(work, "round_r5_repair.json")
        _write_json(rec5_path, rec)
        rc, _, _ = _selftest_vector(
            ["--append", rec5_path, "--ledger", r5_ledger])
        if rc != 0:
            fails.append("R5 seed append should rc=0 (rc=%d)" % rc)
        with open(r5_ledger, "ab") as handle:
            handle.write(b'{"id": "torn", "act')
        rc, _, _ = _selftest_vector(["--recover", "--ledger", r5_ledger])
        if rc != 0:
            fails.append("R5 recover should rc=0 (rc=%d)" % rc)
        rc, out, _ = _selftest_vector(
            ["--append", rec5_path, "--ledger", r5_ledger])
        if rc != 0 or "duplicate-skip id=" not in out:
            fails.append("R5 re-append should duplicate-skip rc=0 proving "
                         "the seen set survived (rc=%d out=%r)" % (rc, out))

        # R6 usage face: --recover conflicts rc 2; absent ledger rc 9.
        rc, _, _ = _selftest_vector(
            ["--recover", "--append", rec_path, "--ledger", r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --append should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--recover", "--read", "--ledger", r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --read should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--recover", "--state", "--domain", "repair", "--ledger",
             r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --state should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--recover", "--stats", "--ledger", r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --stats should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(["--recover", "--selftest"])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --selftest should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--recover", "--domain", "repair", "--ledger", r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --recover --domain should rc=2 (rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--dry-run", "--read", "--ledger", r5_ledger])
        if rc != EXIT_USAGE:
            fails.append("R6 --dry-run without --recover should rc=2 "
                         "(rc=%d)" % rc)
        rc, _, _ = _selftest_vector(
            ["--recover", "--ledger",
             os.path.join(work, "recover-absent.jsonl")])
        if rc != EXIT_INPUT:
            fails.append("R6 --recover on an absent ledger should rc=9 "
                         "(rc=%d)" % rc)

        # RE1 a clean ledger with trailing blank lines is idempotent data:
        # quarantined_bytes 0, no sidecars, bytes hold (dry-run first).
        re1_ledger = os.path.join(work, "recover-blank.jsonl")
        with open(re1_ledger, "wb") as handle:
            handle.write(r_prefix + b"\n")
        re1_bytes = open(re1_ledger, "rb").read()
        rc, out, _ = _selftest_vector(
            ["--recover", "--dry-run", "--ledger", re1_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("quarantined_bytes") != 0 \
                or plan.get("backup") != "" or plan.get("quarantine") != "":
            fails.append("RE1 clean dry-run plan wrong (rc=%d out=%r)"
                         % (rc, out))
        rc, out, _ = _selftest_vector(["--recover", "--ledger", re1_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("quarantined_bytes") != 0:
            fails.append("RE1 clean recover should rc=0 quarantined_bytes=0 "
                         "(rc=%d out=%r)" % (rc, out))
        if open(re1_ledger, "rb").read() != re1_bytes:
            fails.append("RE1 clean recover must hold ledger bytes")
        if _sidecars("recover-blank.jsonl"):
            fails.append("RE1 clean recover must not create sidecars")

        # RE2 an unterminated final row is uncommitted by the canon law:
        # it is quarantined verbatim, the committed prefix is kept.
        re2_ledger = os.path.join(work, "recover-unterminated.jsonl")
        re2_open = b'{"schema": "rocqwash-prm-ledger/1", "id": "RE2"}'
        with open(re2_ledger, "wb") as handle:
            handle.write(r_prefix + re2_open)
        rc, out, _ = _selftest_vector(["--recover", "--ledger", re2_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("kept_rows") != 2 \
                or plan.get("quarantined_bytes") != len(re2_open):
            fails.append("RE2 unterminated-row plan wrong (rc=%d out=%r)"
                         % (rc, out))
        if plan and os.path.isfile(plan.get("quarantine", "")):
            if open(plan["quarantine"], "rb").read() != re2_open:
                fails.append("RE2 quarantine should hold the open row "
                             "verbatim")
        else:
            fails.append("RE2 quarantine sidecar missing (out=%r)" % out)
        if open(re2_ledger, "rb").read() != r_prefix:
            fails.append("RE2 ledger should keep only the committed prefix")

        # RE3 an all-corrupt ledger is pure tail: kept_rows 0, ledger
        # truncates empty, backup holds the original bytes.
        re3_ledger = os.path.join(work, "recover-allcorrupt.jsonl")
        re3_pre = b"garbage\nmore garbage\n"
        with open(re3_ledger, "wb") as handle:
            handle.write(re3_pre)
        rc, out, _ = _selftest_vector(["--recover", "--ledger", re3_ledger])
        plan = _plan(out)
        if rc != 0 or plan is None or plan.get("kept_rows") != 0 \
                or plan.get("quarantined_bytes") != len(re3_pre):
            fails.append("RE3 all-corrupt plan wrong (rc=%d out=%r)"
                         % (rc, out))
        if open(re3_ledger, "rb").read() != b"":
            fails.append("RE3 ledger should truncate to empty")
        if plan and os.path.isfile(plan.get("backup", "")):
            if open(plan["backup"], "rb").read() != re3_pre:
                fails.append("RE3 backup should equal the original bytes")
        else:
            fails.append("RE3 backup sidecar missing (out=%r)" % out)

        # RE4 sidecar collision under a frozen clock: an already existing
        # target refuses rc 9, ledger untouched, quarantine not written.
        re4_ledger = os.path.join(work, "recover-collision.jsonl")
        with open(re4_ledger, "wb") as handle:
            handle.write(r_prefix + b'{"torn"')
        frozen = datetime.datetime(2026, 12, 14, 12, 0, 0,
                                   tzinfo=datetime.timezone.utc)
        frozen_stamp = frozen.strftime("%Y%m%dT%H%M%SZ")
        clash = "%s.prerecover-%s.bak" % (re4_ledger, frozen_stamp)
        with open(clash, "wb") as handle:
            handle.write(b"stale")
        saved_utcnow = globals()["utcnow"]
        globals()["utcnow"] = lambda: frozen
        try:
            re4_bytes = open(re4_ledger, "rb").read()
            rc, _, err = _selftest_vector(
                ["--recover", "--ledger", re4_ledger])
            if rc != EXIT_INPUT or "already exists" not in err \
                    or frozen_stamp not in err:
                fails.append("RE4 collision should rc=9 naming the target "
                             "(rc=%d err=%r)" % (rc, err))
            if open(re4_ledger, "rb").read() != re4_bytes:
                fails.append("RE4 collision refuse must leave the ledger "
                             "untouched")
            if os.path.exists("%s.quarantine-%s.txt"
                              % (re4_ledger, frozen_stamp)):
                fails.append("RE4 collision refuse must not write the "
                             "quarantine")
        finally:
            globals()["utcnow"] = saved_utcnow
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fails:
        for line in fails:
            sys.stderr.write("SELFTEST FAIL %s\n" % line)
        return EXIT_SELFTEST
    sys.stdout.write("%s (29 vectors)\n" % SELFTEST_MARK)
    return EXIT_OK


def build_parser():
    parser = argparse.ArgumentParser(
        prog="prm_ledger.py",
        description="PRM calibration ledger: append/read/state/stats/"
                    "recover docs/prm-calibration-ledger.jsonl (schema "
                    "rocqwash-prm-ledger/1, idempotent seen set, "
                    "append-only).")
    parser.add_argument("--append", default="",
                        help="round record json to append (round, rubric_ver, "
                             "domain, pilot_n, metrics, verdict "
                             "admitted|not-admitted|pending, actor, batch)")
    parser.add_argument("--read", action="store_true",
                        help="read rows back (optional --domain filter)")
    parser.add_argument("--state", action="store_true",
                        help="report {domain, admission_state, last_round} "
                             "(requires --domain)")
    parser.add_argument("--stats", action="store_true",
                        help="fold the ledger into one aggregate line "
                             "{domains, rows, total_domains} (optional "
                             "--domain narrows; zero match exits 9)")
    parser.add_argument("--recover", action="store_true",
                        help="torn-tail crash recovery: back the whole "
                             "ledger up byte-for-byte, truncate to the last "
                             "committed row, quarantine the torn tail "
                             "verbatim; interior damage refuses rc 9")
    parser.add_argument("--dry-run", action="store_true",
                        help="recover only: print the plan plus a bounded "
                             "tail preview, write nothing")
    parser.add_argument("--domain", default="",
                        help="read/state/stats: exact domain filter "
                             "(--state requires it)")
    parser.add_argument("--ledger", default="", help="ledger path override")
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
        if (args.append or args.read or args.state or args.stats
                or args.recover or args.dry_run or args.domain):
            parser.error("--selftest takes no run flags")
        return selftest()
    if args.recover:
        if (args.append or args.read or args.state or args.stats
                or args.selftest or args.domain):
            parser.error("--recover takes no other action flags")
    elif args.dry_run:
        parser.error("--dry-run is only valid with --recover")
    actions = [bool(args.append), args.read, args.state, args.stats,
               args.recover]
    if sum(actions) != 1:
        parser.error("exactly one of --append P | --read [--domain D] | "
                     "--state --domain D | --stats [--domain D] | "
                     "--recover [--dry-run] is required")
    if args.state and not args.domain:
        parser.error("--state needs --domain D")
    try:
        return run(args, Streams())
    except (InputError, CorruptLedger) as exc:
        sys.stderr.write("%s: %s\n" % (TOOL, exc))
        return EXIT_INPUT


if __name__ == "__main__":
    sys.exit(main())
