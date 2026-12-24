#!/usr/bin/env python3
# -*- coding: ascii -*-
"""task_ledger: append-only coordination task ledger (engine plugin face).

This face is the durable bookkeeping leg of the coordination-native intake.
One JSONL row per accepted task; rows are only ever appended -- this face
never rewrites or truncates a ledger it did not write.  Pure stdlib, zero
network, zero subprocess (the selftest drives the same functions the CLI
drives, in-process).

Row contract (schema rocqwash-task-ledger/1)
--------------------------------------------
One JSON object per line, exact key set:

    {
      "schema":     "rocqwash-task-ledger/1",
      "task_id":    non-empty ASCII string (the row identity),
      "goal_ref":   non-empty string (the task's goal reference),
      "route":      non-empty string (the channel/route decision),
      "budget":     finite number > 0, or the literal string "unspecified",
      "ts_kind":    non-empty string matching ^[a-z0-9][a-z0-9._-]*$
                    (a KIND token, not a timestamp value: "runtime-utc",
                    "ask-provided", ... -- no clock value rides the row),
      "fingerprint": 64 lowercase hex chars
    }

The four carrier fields of the seen set are goal_ref, route, budget and
ts_kind; task_id is the id axis and stays outside the fingerprint, exactly
the exp_port contract (tools/exp_port.py: the seen-set key contract,
"the fingerprint does not cover it, so the idempotent seen set" note for
out-of-fingerprint fields).

Idempotent seen set (exp_port contract)
---------------------------------------
  - an explicit task_id already present with the SAME fingerprint -> loud
    no-op "duplicate-skip ... axis=id", existing id echoed, rc0, zero
    writes (the idempotent replay);
  - an explicit task_id already present with a DIFFERENT fingerprint ->
    "id-conflict ... axis=id-conflict", rc4, zero writes: an id never
    supersedes a settled row's content, and an id collision is never
    silently laundered into an rc0 replay -- idempotent replay and id
    supersede must stay distinguishable;
  - a fingerprint already present (same four carrier fields under a
    different task_id) -> loud no-op "duplicate-skip ... axis=fingerprint",
    the existing row's task_id echoed, rc0, zero writes;
  - so retries and replays are idempotent: resume = replay of settled
    entries, a settled row is never appended twice (official engine
    journal semantics: recorded once, replayed on resume, never shown
    twice -- dynamic-workflows SKILL.md sections 8 and 13; engine
    rwf_spec.py journal contract section).

When --task-id is omitted the face mints "TL-<YYYYMMDD>-<NNNN>",
continuing the per-date sequence already on disk (exp_port mint_id
precedent), through append_minted: two processes racing the same
sequence can mint the same id, so a losing append is re-minted from the
refreshed ledger and retried (bounded by MINT_RETRIES, then rc4
fail-loud), and an append that lands under an id a concurrent appender
just took (a mid-write twin) is reported axis=id-conflict-midwrite rc4
instead of silently shadowing one of the two rows.  A raced task is
never dropped silently.  Minting is the ONLY clock use in this face, and
the intake plugin always supplies an explicit task_id, so the intake
path is clock-free (uplink precedent: no clock in the logic).

Ledger path resolution
----------------------
    --ledger PATH  >  env ROCWASH_TASK_LEDGER  >  <cwd>/docs/task-ledger.jsonl

The default mirrors the PRM ledger face default ("<cwd>/docs/", see the
PRM release VERSIONING.md section 2 note); run from the rocqwash repo
root the ledger lands at docs/task-ledger.jsonl.

Validation (fail-loud, field-named)
-----------------------------------
Every usage fault prints one line on stderr and exits rc2:

    FAULT task_ledger append: field <name> must <rule>, got <value>

Ledger-side faults (a ledger this face cannot parse, or a row whose
stored fingerprint does not match the recomputed fingerprint of its own
carrier fields -- a hand-edited ledger is a divergence-family fault)
print "task_ledger: <reason>" on stderr and exit rc9.  Nothing
masquerades: usage faults and ledger faults never blend.

Exit codes
----------
    0  append landed or duplicate-skipped / read matched
    2  usage fault (bad argument, field named)
    4  id conflict (explicit-id supersede over different content, a
       mid-write mint-race twin, or exhausted mint retries; the message
       names the axis: id-conflict / id-conflict-midwrite /
       mint-retries-exhausted)
    9  ledger-side fault (unreadable, not JSON, contract-violating row,
       fingerprint mismatch)

Determinism: append/read output lines are deterministic for the same
inputs and ledger bytes; the row carries no timestamp.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys

FACE = "task_ledger"
SCHEMA = "rocqwash-task-ledger/1"
RC_OK = 0
RC_USAGE = 2
RC_CONFLICT = 4
RC_LEDGER = 9
AXIS_MIDWRITE = "id-conflict-midwrite"

CARRIER_FIELDS = ("goal_ref", "route", "budget", "ts_kind")
ROW_FIELDS = ("schema", "task_id") + CARRIER_FIELDS + ("fingerprint",)
SEP = "\x1f"
ID_PREFIX = "TL-"
ID_TAIL_RE = re.compile(r"^[0-9]{4}$")
MINT_RETRIES = 5
TS_KIND_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
BUDGET_UNSPECIFIED = "unspecified"
ENV_LEDGER = "ROCWASH_TASK_LEDGER"
DEFAULT_LEAF = os.path.join("docs", "task-ledger.jsonl")


class LedgerFault(Exception):
    """Raised on a ledger this face cannot parse or verify; callers exit 9."""


def _canonical(value):
    """Canonical string form of one carrier value (json, sorted keys)."""
    return json.dumps(value, sort_keys=True, ensure_ascii=True)


def fingerprint(goal_ref, route, budget, ts_kind):
    """Stable content key over the four carrier fields (exp_port contract)."""
    payload = SEP.join(_canonical(v) for v in (goal_ref, route, budget, ts_kind))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def resolve_ledger(explicit=None):
    """Ledger path: --ledger arg > env var > <cwd>/docs/task-ledger.jsonl."""
    if explicit:
        return explicit
    env = os.environ.get(ENV_LEDGER, "")
    if env:
        return env
    return os.path.join(os.getcwd(), DEFAULT_LEAF)


def valid_budget(value):
    """Finite number > 0, or the literal string "unspecified"."""
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return value == value and value not in (float("inf"), float("-inf")) \
            and value > 0
    return value == BUDGET_UNSPECIFIED


def valid_ts_kind(value):
    return isinstance(value, str) and TS_KIND_RE.match(value) is not None


def valid_task_id(value):
    return isinstance(value, str) and value != "" and all(ord(c) < 128
                                                          for c in value)


def mint_id(entries, now):
    """TL-<YYYYMMDD>-<NNNN>, continuing the per-date sequence on disk."""
    prefix = ID_PREFIX + now.strftime("%Y%m%d") + "-"
    top = 0
    for entry in entries:
        eid = entry.get("task_id", "")
        if isinstance(eid, str) and eid.startswith(prefix):
            tail = eid[len(prefix):]
            if ID_TAIL_RE.match(tail):
                top = max(top, int(tail))
    return "%s%04d" % (prefix, top + 1)


def read_ledger(path):
    """Read and verify a ledger; [] when absent.  Violations raise LedgerFault."""
    if not os.path.exists(path):
        return []
    entries = []
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, 1):
            text = raw.strip()
            if not text:
                continue
            try:
                row = json.loads(text)
            except ValueError as exc:
                raise LedgerFault(
                    "ledger row %d is not JSON: %s (%s)" % (lineno, path, exc))
            if not isinstance(row, dict):
                raise LedgerFault(
                    "ledger row %d is not a JSON object: %s" % (lineno, path))
            missing = [k for k in ROW_FIELDS if k not in row]
            extra = [k for k in row if k not in ROW_FIELDS]
            if missing:
                raise LedgerFault(
                    "ledger row %d missing field(s) %s (exact contract %s): %s"
                    % (lineno, ",".join(missing), ",".join(ROW_FIELDS), path))
            if extra:
                raise LedgerFault(
                    "ledger row %d unknown field(s) %s (exact contract %s): %s"
                    % (lineno, ",".join(extra), ",".join(ROW_FIELDS), path))
            if row["schema"] != SCHEMA:
                raise LedgerFault(
                    "ledger row %d schema %r is not %r: %s"
                    % (lineno, row["schema"], SCHEMA, path))
            if not valid_task_id(row["task_id"]):
                raise LedgerFault(
                    "ledger row %d field task_id must be a non-empty ASCII "
                    "string: %s" % (lineno, path))
            for key in ("goal_ref", "route"):
                if not (isinstance(row[key], str) and row[key] != ""):
                    raise LedgerFault(
                        "ledger row %d field %s must be a non-empty string: %s"
                        % (lineno, key, path))
            if not valid_budget(row["budget"]):
                raise LedgerFault(
                    "ledger row %d field budget must be a finite number > 0 "
                    "or %r: %s" % (lineno, BUDGET_UNSPECIFIED, path))
            if not valid_ts_kind(row["ts_kind"]):
                raise LedgerFault(
                    "ledger row %d field ts_kind must match ^[a-z0-9][a-z0-9._-]*$: %s"
                    % (lineno, path))
            mark = row["fingerprint"]
            if not (isinstance(mark, str) and len(mark) == 64
                    and all(c in "0123456789abcdef" for c in mark)):
                raise LedgerFault(
                    "ledger row %d field fingerprint must be 64 lowercase hex: %s"
                    % (lineno, path))
            expect = fingerprint(row["goal_ref"], row["route"],
                                 row["budget"], row["ts_kind"])
            if mark != expect:
                raise LedgerFault(
                    "ledger row %d fingerprint mismatch (stored %s, recomputed "
                    "%s over its own carrier fields): %s"
                    % (lineno, mark[:12], expect[:12], path))
            entries.append(row)
    return entries


def append_row(task_id, goal_ref, route, budget, ts_kind, ledger_path=None,
               dry_run=False, now=None):
    """Append one row (idempotent on replays, loud on an id supersede).

    Returns (rc, message, task_id).  rc is RC_OK on append and on both
    duplicate-skip axes; callers that need the row appended must treat the
    duplicate-skip message as the settled replay confirmation, never as a
    failure.  An id collision over DIFFERENT content -- an explicit-id
    supersede, or a mid-write twin from a raced mint -- is RC_CONFLICT
    with the axis named in the message: idempotent replay (rc0 axis=id)
    and an id collision (rc4) must stay distinguishable, so a raced task
    is never silently dropped.
    """
    if not valid_task_id(task_id):
        raise UsageFault("field task_id must be a non-empty ASCII string, "
                         "got %r" % (task_id,))
    if not (isinstance(goal_ref, str) and goal_ref != ""):
        raise UsageFault("field goal_ref must be a non-empty string, got %r"
                         % (goal_ref,))
    if not (isinstance(route, str) and route != ""):
        raise UsageFault("field route must be a non-empty string, got %r"
                         % (route,))
    if not valid_budget(budget):
        raise UsageFault("field budget must be a finite number > 0 or %r, "
                         "got %r" % (BUDGET_UNSPECIFIED, budget))
    if not valid_ts_kind(ts_kind):
        raise UsageFault("field ts_kind must match ^[a-z0-9][a-z0-9._-]*$, "
                         "got %r" % (ts_kind,))
    path = resolve_ledger(ledger_path)
    try:
        entries = read_ledger(path)
    except LedgerFault as exc:
        sys.stderr.write("task_ledger: %s\n" % exc)
        return RC_LEDGER, "ledger fault", None
    fp = fingerprint(goal_ref, route, budget, ts_kind)
    seen_ids = {}
    seen_fps = {}
    for entry in entries:
        seen_ids.setdefault(entry["task_id"], entry)
        seen_fps.setdefault(entry["fingerprint"], entry)
    if task_id in seen_ids:
        if seen_ids[task_id]["fingerprint"] == fp:
            return RC_OK, "duplicate-skip task_id=%s axis=id ledger=%s" % (
                task_id, path), task_id
        return RC_CONFLICT, (
            "id-conflict task_id=%s axis=id-conflict ledger=%s (the settled "
            "row with this id carries a different fingerprint; an explicit "
            "id never supersedes settled content and a replay keeps rc0 "
            "axis=id -- re-append with a fresh explicit task_id)"
            % (task_id, path)), None
    if fp in seen_fps:
        existing = seen_fps[fp]["task_id"]
        return RC_OK, "duplicate-skip task_id=%s axis=fingerprint ledger=%s" % (
            existing, path), existing
    row = {
        "schema": SCHEMA,
        "task_id": task_id,
        "goal_ref": goal_ref,
        "route": route,
        "budget": budget,
        "ts_kind": ts_kind,
        "fingerprint": fp,
    }
    line = json.dumps(row, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))
    if dry_run:
        return RC_OK, "dry-run task_id=%s ledger=%s (zero writes)" % (
            task_id, path), task_id
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    # Mid-write twin check: a concurrent appender can land a different
    # fingerprint under this id between our pre-check read and the append.
    # The volume is append-only, so both rows stay -- but the race is
    # reported loud (the seen set keeps the first row), never silent.
    try:
        entries_after = read_ledger(path)
    except LedgerFault as exc:
        sys.stderr.write("task_ledger: %s\n" % exc)
        return RC_LEDGER, "ledger fault", None
    twin_fps = set(e["fingerprint"] for e in entries_after
                   if e["task_id"] == task_id)
    if twin_fps - {fp}:
        return RC_CONFLICT, (
            "id-conflict task_id=%s axis=%s ledger=%s "
            "(a concurrent append landed a different fingerprint under this "
            "id while our pre-check read a stale ledger; both rows stay on "
            "the append-only volume and the seen set keeps the first -- the "
            "ambiguous pair needs operator attention, since a like-for-like "
            "re-append dedupes onto the twin row rather than a fresh id)"
            % (task_id, AXIS_MIDWRITE, path)), None
    return RC_OK, "appended task_id=%s ledger=%s" % (task_id, path), task_id


def append_minted(goal_ref, route, budget, ts_kind, ledger_path=None,
                  dry_run=False, now=None, retries=MINT_RETRIES):
    """Mint-and-append with a bounded id-conflict retry (the mint race fix).

    Two processes racing the per-date sequence can mint the same
    TL-<YYYYMMDD>-<NNNN>.  The loser's append_row now returns RC_CONFLICT
    (axis=id-conflict, rc4) instead of an rc0 duplicate-skip that would
    silently drop its task; this helper re-mints from the refreshed ledger
    and retries, so the raced task lands under the next id.  After
    `retries` conflicts it fails loud with rc4 (axis=mint-retries-exhausted)
    and row_id None -- never a silent drop, never an unbounded loop.

    A mid-write twin (the twin row lands between our pre-check and the
    append, so append_row only sees it on its post-append verify) is also
    RC_CONFLICT, and it is NOT retried here: the bounded retry covers only
    the pre-check axis (id-conflict).  The volume already carries an
    ambiguous id pair that needs operator attention -- re-minting cannot
    clean it (the volume is append-only), and because the twin row carries
    our own fingerprint, a retry would not land a fresh id at all: the
    fingerprint seen-set trips first and returns rc0 duplicate-skip
    pointing at the twin's ambiguous id, relabeling our task onto the
    other task's id.  The twin therefore propagates loud rc4
    (axis=id-conflict-midwrite, row_id None).  Clock use stays confined to
    the minted path (`now` injection keeps the selftest clock-free-running
    and the intake path clock-free).
    """
    path = resolve_ledger(ledger_path)
    for attempt in range(max(1, retries)):
        try:
            entries = read_ledger(path)
        except LedgerFault as exc:
            sys.stderr.write("task_ledger: %s\n" % exc)
            return RC_LEDGER, "ledger fault", None
        clock = now if now is not None else datetime.datetime.now(
            datetime.timezone.utc)
        task_id = mint_id(entries, clock)
        rc, message, row_id = append_row(task_id, goal_ref, route, budget,
                                         ts_kind, ledger_path=ledger_path,
                                         dry_run=dry_run)
        if rc != RC_CONFLICT:
            return rc, message, row_id
        if "axis=%s" % AXIS_MIDWRITE in message:
            # Mid-write twin: the volume already carries the ambiguous id
            # pair and append-only keeps both rows.  Retrying cannot clean
            # it, and the twin row carries our own fingerprint, so a re-mint
            # would trip the fingerprint seen-set and return rc0 under the
            # twin's ambiguous id -- fail loud instead, operator attends.
            return rc, message, row_id
    return RC_CONFLICT, (
        "id-conflict task_id=minted axis=mint-retries-exhausted ledger=%s "
        "(the per-date sequence kept colliding under concurrent minting; "
        "append with an explicit --task-id)" % path), None


class UsageFault(Exception):
    """Raised on a bad argument; callers exit 2 with the field named."""


def _fault(message):
    sys.stderr.write("FAULT task_ledger: %s\n" % message)
    sys.exit(RC_USAGE)


def _cmd_append(args):
    if not valid_ts_kind(args.ts_kind):
        _fault("--ts-kind must match ^[a-z0-9][a-z0-9._-]*$ (field ts_kind), "
               "got %r" % (args.ts_kind,))
    if args.budget is None:
        budget = BUDGET_UNSPECIFIED
    else:
        try:
            budget = json.loads(args.budget)
        except ValueError:
            budget = args.budget
        if not valid_budget(budget):
            _fault("--budget must be a finite number > 0 or the literal "
                   "string %r (field budget), got %r"
                   % (BUDGET_UNSPECIFIED, args.budget))
    for name, value in (("goal-ref", args.goal_ref), ("route", args.route)):
        if not (isinstance(value, str) and value != ""):
            _fault("--%s must be a non-empty string (field %s)"
                   % (name.replace("-", "_"), name.replace("-", "_")))
    if args.task_id is not None:
        rc, message, _row_id = append_row(
            args.task_id, args.goal_ref, args.route, budget, args.ts_kind,
            ledger_path=args.ledger, dry_run=args.dry_run)
    else:
        rc, message, _row_id = append_minted(
            args.goal_ref, args.route, budget, args.ts_kind,
            ledger_path=args.ledger, dry_run=args.dry_run)
    sys.stdout.write("%s\n" % message)
    return rc


def _cmd_read(args):
    path = resolve_ledger(args.ledger)
    try:
        entries = read_ledger(path)
    except LedgerFault as exc:
        sys.stderr.write("task_ledger: %s\n" % exc)
        return RC_LEDGER
    total = len(entries)
    sys.stdout.write("read: %d/%d entries matched ledger=%s\n"
                     % (total, total, path))
    for entry in entries:
        # Locale-proof canonical stdout (ensure_ascii=True: identical bytes
        # on every console codepage; consumers decode the JSON).
        sys.stdout.write(json.dumps(entry, ensure_ascii=True, sort_keys=True,
                                    separators=(",", ":")) + "\n")
    return RC_OK


def _mini_entries(path):
    """Two settled rows for the read vector (written onto the given ledger)."""
    rc1, _m1, _i1 = append_row("task-a", "goal-a", "workflow", 30,
                               "runtime-utc", ledger_path=path)
    rc2, _m2, _i2 = append_row("task-b", "goal-b", "workflow+GAP-X",
                               BUDGET_UNSPECIFIED, "ask-provided",
                               ledger_path=path)
    return rc1, rc2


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
    tmp = tempfile.mkdtemp(prefix="task_ledger_selftest_")
    try:
        # v01 happy append lands one row and read-back verifies.
        path = os.path.join(tmp, "v01.jsonl")
        rc, msg, tid = append_row("task-1", "goal-1", "workflow", 30,
                                  "runtime-utc", ledger_path=path)
        entries = read_ledger(path)
        results.append(_report(
            "v01", "happy append + read-back", 
            rc == RC_OK and tid == "task-1" and len(entries) == 1
            and entries[0]["goal_ref"] == "goal-1",
            "rc0, one row, carrier round-trip", [msg, str(len(entries))]))

        # v02 explicit-id collision over different content: rc4
        # axis=id-conflict, zero writes (the idempotent replay of the SAME
        # content stays rc0 axis=id -- see v13; a supersede attempt must
        # stay distinguishable from a replay).
        rc, msg, tid = append_row("task-1", "goal-CHANGED", "workflow", 99,
                                  "runtime-utc", ledger_path=path)
        entries = read_ledger(path)
        results.append(_report(
            "v02", "explicit-id supersede over different content is rc4",
            rc == RC_CONFLICT and "axis=id-conflict" in msg and tid is None
            and len(entries) == 1
            and entries[0]["goal_ref"] == "goal-1",
            "rc4 axis=id-conflict, zero new rows, settled row intact",
            [msg, str(len(entries))]))

        # v03 fingerprint duplicate skip: different id, same carrier fields.
        rc, msg, tid = append_row("task-OTHER", "goal-1", "workflow", 30,
                                  "runtime-utc", ledger_path=path)
        entries = read_ledger(path)
        results.append(_report(
            "v03", "fingerprint duplicate is a loud no-op",
            rc == RC_OK and "axis=fingerprint" in msg and tid == "task-1"
            and len(entries) == 1,
            "rc0, axis=fingerprint, zero new rows", [msg, str(len(entries))]))

        # v04 budget usage faults (field named, zero writes).
        path4 = os.path.join(tmp, "v04.jsonl")
        faults = 0
        for bad in (0, -1, "not-a-number", True):
            try:
                append_row("t4", "g", "r", bad, "runtime-utc", ledger_path=path4)
                faults += 1
            except UsageFault as exc:
                if "field budget" not in str(exc):
                    faults += 1
        results.append(_report(
            "v04", "budget faults named at field budget",
            faults == 0 and not os.path.exists(path4),
            "UsageFault naming field budget, zero writes", [str(faults)]))

        # v05 empty goal_ref usage fault.
        try:
            append_row("t5", "", "r", 1, "runtime-utc",
                       ledger_path=os.path.join(tmp, "v05.jsonl"))
            ok5 = False
            got5 = ["no fault raised"]
        except UsageFault as exc:
            ok5 = "field goal_ref" in str(exc)
            got5 = [str(exc)]
        results.append(_report("v05", "empty goal_ref fault",
                               ok5, "UsageFault naming field goal_ref", got5))

        # v06 ts_kind grammar fault.
        try:
            append_row("t6", "g", "r", 1, "Bad Kind!",
                       ledger_path=os.path.join(tmp, "v06.jsonl"))
            ok6 = False
            got6 = ["no fault raised"]
        except UsageFault as exc:
            ok6 = "field ts_kind" in str(exc)
            got6 = [str(exc)]
        results.append(_report("v06", "ts_kind grammar fault",
                               ok6, "UsageFault naming field ts_kind", got6))

        # v07 corrupt ledger row (not JSON) -> rc9 on read.
        path7 = os.path.join(tmp, "v07.jsonl")
        with open(path7, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("{not json}\n")
        try:
            read_ledger(path7)
            ok7 = False
            got7 = ["no fault raised"]
        except LedgerFault as exc:
            ok7 = "not JSON" in str(exc)
            got7 = [str(exc)]
        results.append(_report("v07", "corrupt row read fault",
                               ok7, "LedgerFault 'not JSON'", got7))

        # v08 fingerprint tamper on read -> LedgerFault (C9 divergence family).
        path8 = os.path.join(tmp, "v08.jsonl")
        rc, _m, _t = append_row("t8", "g8", "workflow", 5, "runtime-utc",
                                ledger_path=path8)
        with open(path8, "r", encoding="utf-8") as handle:
            text = handle.read()
        tampered = text.replace(
            json.loads(text)["fingerprint"], "0" * 64)
        with open(path8, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(tampered)
        try:
            read_ledger(path8)
            ok8 = False
            got8 = ["no fault raised"]
        except LedgerFault as exc:
            ok8 = "fingerprint mismatch" in str(exc)
            got8 = [str(exc)]
        results.append(_report("v08", "tampered fingerprint read fault",
                               ok8 and rc == RC_OK,
                               "LedgerFault 'fingerprint mismatch'", got8))

        # v09 unknown extra field read fault (strict shape).
        path9 = os.path.join(tmp, "v09.jsonl")
        rc, _m, _t = append_row("t9", "g9", "workflow", 5, "runtime-utc",
                                ledger_path=path9)
        with open(path9, "r", encoding="utf-8") as handle:
            text = handle.read()
        row = json.loads(text)
        row["extra"] = 1
        with open(path9, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(row, sort_keys=True,
                                    separators=(",", ":")) + "\n")
        try:
            read_ledger(path9)
            ok9 = False
            got9 = ["no fault raised"]
        except LedgerFault as exc:
            ok9 = "unknown field" in str(exc)
            got9 = [str(exc)]
        results.append(_report("v09", "unknown extra field read fault",
                               ok9 and rc == RC_OK,
                               "LedgerFault 'unknown field'", got9))

        # v10 dry-run appends nothing.
        path10 = os.path.join(tmp, "v10.jsonl")
        rc, msg, _t = append_row("t10", "g10", "workflow", 5, "runtime-utc",
                                 ledger_path=path10, dry_run=True)
        results.append(_report(
            "v10", "dry-run zero writes",
            rc == RC_OK and "dry-run" in msg and not os.path.exists(path10),
            "rc0, dry-run message, no file", [msg]))

        # v11 minted ids continue the per-date sequence (clock injected).
        path11 = os.path.join(tmp, "v11.jsonl")
        rc1, rc2 = _mini_entries(path11)
        first = mint_id(read_ledger(path11) if os.path.exists(path11) else [],
                        datetime.datetime(2026, 12, 12, tzinfo=datetime.timezone.utc))
        with open(path11, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(
                {"schema": SCHEMA, "task_id": first, "goal_ref": "g",
                 "route": "r", "budget": 1, "ts_kind": "runtime-utc",
                 "fingerprint": fingerprint("g", "r", 1, "runtime-utc")},
                sort_keys=True, separators=(",", ":")) + "\n")
        second = mint_id(read_ledger(path11),
                         datetime.datetime(2026, 12, 12, tzinfo=datetime.timezone.utc))
        seq_ok = (rc1 == RC_OK and rc2 == RC_OK and first.startswith(ID_PREFIX)
                  and first.endswith("-0001") and second.endswith("-0002"))
        results.append(_report(
            "v11", "minted id continues the per-date sequence",
            seq_ok, "TL-<date>-0001 then -0002", [first, second]))

        # v12 read round-trip count line.
        rc, msg, _t = append_row("task-c", "goal-c", "workflow", 1,
                                 "runtime-utc", ledger_path=path11)
        out_path = path11
        entries = read_ledger(out_path)
        line_form = "read: %d/%d entries matched" % (len(entries), len(entries))
        results.append(_report(
            "v12", "read round-trip count",
            rc == RC_OK and msg.startswith("appended") and len(entries) == 4
            and line_form == "read: 4/4 entries matched",
            "read: 4/4 entries matched", [msg, line_form]))

        # v13 byte-identical replay: same content re-append after a real
        # append skips on the fingerprint axis with the ledger unchanged.
        path13 = os.path.join(tmp, "v13.jsonl")
        append_row("t13a", "g13", "workflow", 7, "runtime-utc", ledger_path=path13)
        rc, msg, _t = append_row("t13a", "g13", "workflow", 7, "runtime-utc",
                                 ledger_path=path13)
        entries = read_ledger(path13)
        results.append(_report(
            "v13", "settled-row replay appends nothing",
            rc == RC_OK and "axis=id" in msg and len(entries) == 1,
            "rc0, one settled row", [msg, str(len(entries))]))

        # v14 default path resolution mirrors the PRM ledger default.
        # Both sides compare through os.path.realpath: macOS mounts /var
        # as a symlink to /private/var and Darwin getcwd returns the
        # physical spelling, so raw string equality compares two
        # spellings of one directory and false-reds on macOS (the
        # mac-verify advisory red: case t_rwf_battery, vectors v14 root
        # + b12 downstream). Normalization forgives only the symlink
        # spelling; a wrong default leaf or a wrong cwd base still reds.
        saved = os.getcwd()
        try:
            os.chdir(tmp)
            resolved = resolve_ledger(None)
            ok14 = os.path.realpath(resolved) == os.path.realpath(
                os.path.join(tmp, "docs", "task-ledger.jsonl"))
            got14 = [resolved]
        finally:
            os.chdir(saved)
        results.append(_report(
            "v14", "default ledger is <cwd>/docs/task-ledger.jsonl",
            ok14, os.path.join("<cwd>", "docs", "task-ledger.jsonl"), got14))

        # v15 mint race: a concurrent appender already landed the id this
        # process was about to mint.  append_minted re-mints from the
        # refreshed ledger and the loser's task lands under the next id
        # (rc0) -- the observable mint collision no longer silently drops
        # the task as an rc0 duplicate-skip.
        path15 = os.path.join(tmp, "v15.jsonl")
        clock15 = datetime.datetime(2026, 12, 13,
                                    tzinfo=datetime.timezone.utc)
        raced_id = mint_id([], clock15)
        rc_pre, _m_pre, _t_pre = append_row(raced_id, "goal-raced",
                                            "workflow", 9, "runtime-utc",
                                            ledger_path=path15)
        rc, msg, tid = append_minted("goal-race-loser", "workflow", 7,
                                     "runtime-utc", ledger_path=path15,
                                     now=clock15)
        entries15 = read_ledger(path15)
        goals15 = [e["goal_ref"] for e in entries15]
        ok15 = (rc_pre == RC_OK and rc == RC_OK
                and tid is not None and tid != raced_id
                and tid.endswith("-0002")
                and len(entries15) == 2
                and "goal-raced" in goals15 and "goal-race-loser" in goals15)
        results.append(_report(
            "v15", "mint collision retries and both tasks land",
            ok15, "rc0, loser re-minted to -0002, both carrier rows on disk",
            [msg, str(tid), str(goals15)]))

        # v16 mid-write twin: a concurrent appender lands a different
        # fingerprint under our id between our pre-check read (stale,
        # empty) and the append.  The append reports the collision loud
        # (rc4 axis=id-conflict-midwrite) instead of silently shadowing
        # one of the two rows; both rows stay on the append-only volume.
        path16 = os.path.join(tmp, "v16.jsonl")
        twin16 = {"schema": SCHEMA, "task_id": "t16",
                  "goal_ref": "g16-twin", "route": "workflow", "budget": 6,
                  "ts_kind": "runtime-utc",
                  "fingerprint": fingerprint("g16-twin", "workflow", 6,
                                             "runtime-utc")}
        with open(path16, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(twin16, sort_keys=True,
                                    separators=(",", ":")) + "\n")
        saved_read16 = read_ledger
        reads16 = []

        def _stale_read16(p):
            reads16.append(p)
            if len(reads16) == 1:
                return []  # what our pre-check saw mid-race: nothing
            return saved_read16(p)

        globals()["read_ledger"] = _stale_read16
        try:
            rc, msg, tid = append_row("t16", "g16", "workflow", 5,
                                      "runtime-utc", ledger_path=path16)
        finally:
            globals()["read_ledger"] = saved_read16
        entries16 = read_ledger(path16)
        ok16 = (rc == RC_CONFLICT and "axis=id-conflict-midwrite" in msg
                and tid is None and len(reads16) == 2
                and len(entries16) == 2)
        results.append(_report(
            "v16", "mid-write id twin reports the conflict loud",
            ok16, "rc4 axis=id-conflict-midwrite, both rows stay", [msg]))

        # v17 minted mid-write twin: the twin row lands between
        # append_minted's pre-read and append_row's pre-check (both stale,
        # empty) and the append.  The minted path must fail loud rc4
        # axis=id-conflict-midwrite and NOT retry: a re-mint cannot clean
        # the ambiguous id pair, and the twin row carries our own
        # fingerprint, so a retry would trip the fingerprint seen-set and
        # return rc0 duplicate-skip under the twin's ambiguous id --
        # relabeling our task onto the other task's id.  The pair stays on
        # the volume for operator attention (2 rows, 1 id, 2 fingerprints)
        # and no third row is written (3 reads = one attempt only).
        path17 = os.path.join(tmp, "v17.jsonl")
        clock17 = datetime.datetime(2026, 12, 13,
                                    tzinfo=datetime.timezone.utc)
        twin17 = {"schema": SCHEMA, "task_id": "TL-20261213-0001",
                  "goal_ref": "g17-rival", "route": "workflow", "budget": 6,
                  "ts_kind": "runtime-utc",
                  "fingerprint": fingerprint("g17-rival", "workflow", 6,
                                             "runtime-utc")}
        with open(path17, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(twin17, sort_keys=True,
                                    separators=(",", ":")) + "\n")
        saved_read17 = read_ledger
        reads17 = []

        def _stale_read17(p):
            reads17.append(p)
            if len(reads17) <= 2:
                return []  # mint view and pre-check both saw a stale empty ledger
            return saved_read17(p)

        globals()["read_ledger"] = _stale_read17
        try:
            rc, msg, tid = append_minted("g17-ours", "workflow", 5,
                                         "runtime-utc", ledger_path=path17,
                                         now=clock17)
        finally:
            globals()["read_ledger"] = saved_read17
        entries17 = read_ledger(path17)
        ids17 = set(e["task_id"] for e in entries17)
        fps17 = set(e["fingerprint"] for e in entries17)
        ok17 = (rc == RC_CONFLICT and "axis=id-conflict-midwrite" in msg
                and tid is None and len(reads17) == 3
                and len(entries17) == 2 and len(ids17) == 1
                and len(fps17) == 2)
        results.append(_report(
            "v17", "minted mid-write twin fails loud and is not retried",
            ok17, "rc4 axis=id-conflict-midwrite, ambiguous pair stays "
                  "(2 rows, 1 id, 2 fingerprints), no third row", [msg]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("SELFTEST %d/%d vectors pass" % (passed, total))
    return RC_OK if passed == total else RC_USAGE


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="append-only coordination task ledger "
                    "(schema rocqwash-task-ledger/1, idempotent seen set; "
                    "pure stdlib, zero network, zero subprocess)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_append = sub.add_parser("append", help="append one row (idempotent)")
    p_append.add_argument("--task-id", default=None,
                          help="row identity; omitted = mint TL-<date>-<seq>")
    p_append.add_argument("--goal-ref", required=True,
                          help="non-empty goal reference (field goal_ref)")
    p_append.add_argument("--route", required=True,
                          help="non-empty route/channel decision (field route)")
    p_append.add_argument("--budget", default=None,
                          help="finite number > 0 or the literal string "
                               "'unspecified' (field budget)")
    p_append.add_argument("--ts-kind", required=True,
                          help="kind token, not a timestamp value "
                               "(field ts_kind)")
    p_append.add_argument("--ledger", default=None,
                          help="ledger JSONL path (default: env %s, then "
                               "<cwd>/docs/task-ledger.jsonl)" % ENV_LEDGER)
    p_append.add_argument("--dry-run", action="store_true",
                          help="report the would-append row, write nothing")
    p_append.set_defaults(func=_cmd_append)
    p_read = sub.add_parser("read", help="read the ledger back (verified)")
    p_read.add_argument("--ledger", default=None,
                        help="ledger JSONL path (default: env %s, then "
                             "<cwd>/docs/task-ledger.jsonl)" % ENV_LEDGER)
    p_read.set_defaults(func=_cmd_read)
    p_selftest = sub.add_parser(
        "selftest", help="run the selftest vectors; rc0 iff every vector passes")
    p_selftest.set_defaults(func=lambda _a: run_selftest())
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
