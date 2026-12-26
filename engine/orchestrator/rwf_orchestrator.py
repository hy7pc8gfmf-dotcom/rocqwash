#!/usr/bin/env python3
# -*- coding: ascii -*-
"""rwf_orchestrator.py (v01) - the orchestration loop driver (engine face).

Purpose.  Drives one orchestrated task end to end over the merged decision
volume (derivations/decision.json, plan tier T2):  task card -> intake
(engine/plugins/task_intake.py) -> plan (planner.py) -> validate (the
engine validator face as a ``python -I`` subprocess; canonical argv form
``validate <spec.json>``, adjudicated ADJ-X1) -> seat-packet emission to
the spawn driver (engine/carriers/zcode_bridge.py contract) -> typed
receipt ingestion -> branch table (round-3 routing-atom criteria) ->
fix-until-green loop (loop contract: round cap, escalation valve, spiral
signal, wall-family short-circuit, evidence-four green condition,
seeded-negative point) -> PRM close (engine/plugins/prm_close.py) ->
receipt.  Pure stdlib, zero network.  Subprocess is used at exactly three
sites: the validator gate, loop gate commands, and PRM face calls (the
latter only inside prm_close).

Stage order (one orchestrated run)
----------------------------------
    1. intake       zero-LLM four-gate block + channel + ledger row
                    (task_intake.intake; the ledger path is pinned inside
                    engine/orchestrator/journal/ so every write stays in
                    the orchestrator write scope)
    2. plan         planner.issue_plan: covered class -> plan out of the
                    matched routing atoms; uncovered class -> gap-born
                    schema-bound draft + GAP-[PLAN]-[n] row (HP1) +
                    sedimentation contract
    3. validate     the driver re-runs the two self-validation gates on
                    the issued plan bytes (gate 1 subprocess; gate 2
                    atom-reference checker); any red = planner red =
                    refusal per T1 (the T2 failure branch is never weaker
                    than T1)
    4. packets      one strict 16-key seat packet per plan seat
                    (decision.json spawn_contract.packet_keys; unknown
                    key is a usage fault; paths-not-contents: the ask
                    PATH + sha ride the packet, never ask bytes); the
                    spawn driver face is engine/carriers/zcode_bridge.py
                    per the carrier openness contract -- when that file
                    is not deployed, packets are parked in
                    spool/<wave-id>/packets/ and the absence is named
                    honestly (never a fabricated dispatch)
    5. receipts     typed receipt ingestion from the spool top level
                    (strict {"seat","state","evidence"} packets; states
                    PASS|FAIL|SKIPPED-honest; idempotent by content
                    sha256; a fabricated-shape packet is a red, never
                    ingested; `_`-prefixed json and the legacy literal
                    `zcode-bridge-context.json` are face bookkeeping,
                    exempt the same family as the bridge's read_spool).
                    The spool is swept twice: once before the loop and
                    once just before PRM close, so seat receipts that
                    land while the loop ran join the adjudication
                    (fullrepair-20261213: the first-pass-only sweep was
                    a timing sever -- this round's seat receipts never
                    reached the adjudicator).  Intake reds ride into the
                    PRM context pre_state (the adjudication input), they
                    are not silent bookkeeping.
    6. branches     the round-3 routing-atom branch table (RT-01..RT-08)
                    matched mechanically against the card symptoms; the
                    artifact-type gate map (GATE_MAP) is a receipt
                    display surface -- loop dynamics consume only its
                    mechanical slice, the compile classification that
                    carries the RT-02 row (evidence-four conjunction);
                    the other rows have no mechanical key on the plan
                    gate shape and are never invented.  The mount-A
                    exception closes that boundary gap: a plan gate
                    carrying heavy_class keys its mechanical row
                    through gate_map_row_for_class, and a managed
                    heavy_class additionally passes the route-ticket
                    pre-gate in run_loop before any spawn (INPUT 3.3
                    items 2-4; the E-ROUTE-TICKET-* codes)
    7. loop         fix-until-green over the plan's gate set:
                    round cap 3 (a budget bound feeding the valve, not a
                    blind-retry license), escalation valve at 2
                    consecutive same-target failures (fires inside the
                    cap; order canon: valve fired + cap not exhausted ->
                    one more capped round, exhausted -> dispatcher
                    recipe), spiral signal at the same error fingerprint
                    on >= 2 rounds, third-round no-new-evidence flag,
                    wall-family short-circuit across >= 2 generations,
                    evidence-four conjunction (RC + PA + MAGIC + MTIME)
                    for compile-classified targets (mtime alone has no
                    probative force), cross-round evidence stitching
                    forbidden (a green verdict must come from one round's
                    same-state gate set)
    8. prm close    prm_close.adjudicate over the ingested receipts
                    (five-point chain; faces resolve registry first ->
                    plugins/prm_faces.json -> repository tools/; an
                    empty receipt set is an honest skipped-honest, never
                    an invented adjudication); the seeded-negative point
                    arms here when the dispatcher supplies sealed
                    negative rows (lane sides never self-cast negatives)
    9. receipt      markdown receipt under engine/orchestrator/
                    receipts/<task_id>.receipt.md (eight sections)

Seeded-negative point (decision.json loop_contract.seeded_negatives)
------------------------------------
    The negatives file is dispatcher-supplied input (--negatives PATH,
    a JSON list of sealed rows); the orchestrator never mints one.
    Armed: every sealed row is built into a pack and shown to the
    declared blind judge hook (pack-only contract); a judge MATCH on any
    seeded negative is a hard red (OR-E-NEGATIVE-MATCH -- the judge face
    is broken; G1 breach; no downgrade), while INSUFFICIENT/MISMATCH
    means the anti-fake-green probe is alive.  Unarmed: the point is
    registered in the receipt as "armed-off (no dispatcher negatives
    supplied)".

Journal contract (append-only; resume = replay)
------------------------------------
    Path: engine/orchestrator/journal/<task_id>.orchestrator.jsonl.  One
    five-key row per settled step: {"step_id","kind","content_sha256",
    "result_ref","ts_kind"}; kinds intake|gate|seat|prm|receipt;
    ts_kind is the constant "first-local-timestamped-event"; no wall
    clock anywhere.  Same content_sha256 replays the settled row
    (idempotent rerun); a same-sha different-verdict divergence is red
    OR-C9-REPLAY-DIVERGE and nothing is appended.  Feedback rows (PRM
    feedback law, nine fields, five-class vocabulary) append to
    journal/<task_id>.feedback.jsonl: one row per driver face call
    (call_point L0-mechanical for the validator gate) plus every row the
    prm_close chain lands.

Promotion (sedimentation trigger)
------------------------------------
    Loop green AND the adjudicator accepted (prm_close status
    "adjudicated" with verdict != "not-admitted") AND the plan is
    gap-born -> exactly one sediment atom is appended to
    sediment/routing-sediment.jsonl (planner.promote re-checks the gap
    shape).  Failed plans are mechanically blocked: no green close, no
    material, no promotion.

Exit codes
----------
    0  run green (loop green; PRM close adjudicated-and-accepted or
       honestly skipped) -- or a clean dry-run close (verdict PLAN:
       planning only, nothing executed, nothing adjudicated, zero RED
       lines; a dry run that produced red lines is exit 1, RED)
    1  run red (loop cap exhausted / judge-face red / PRM chain red /
       PRM verdict not-admitted / planner refusal per T1; every RED
       line printed)
    2  tool-side fault ("FAULT ..." on stderr; never a run red)

Commands
--------
    python -I rwf_orchestrator.py run --task-card CARD.json
            [--index P] [--ledger P] [--sediment P] [--gaps P]
            [--negatives F] [--judge-hook P] [--spool-dir D]
            [--plans-dir D] [--journal J --step-id ID] [--dry-run]
    python -I rwf_orchestrator.py selftest

    --journal J --step-id ID (the E1 seat convention, rwf_spec.py
    journal contract lines 142-158): both flags are a pair --
    --journal without --step-id is a usage fault.  The caller-namespaced
    step-id prefixes every journal step_id this run settles
    ("ID.0.intake", "ID.0.plan", ...), so several runs can share one
    journal file without step_id collisions.  --step-id without
    --journal applies the same prefix to the default per-task journal.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

ORCHESTRATOR_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.path.dirname(ORCHESTRATOR_DIR)
_PLUGINS_DIR = os.path.join(ENGINE_DIR, "plugins")
for _path in (ORCHESTRATOR_DIR, _PLUGINS_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import planner  # noqa: E402  (same directory, pinned above)
import task_intake  # noqa: E402  (engine/plugins, pinned above)
import task_ledger  # noqa: E402  (engine/plugins, pinned above)
import prm_close  # noqa: E402  (engine/plugins, pinned above)
import route_ticket  # noqa: E402  (same directory, pinned above)

FACE = "rwf_orchestrator"
DRIVER_VERSION = "1.0.0"
RC_GREEN = 0
RC_RED = 1
RC_FAULT = 2

TS_KIND = "first-local-timestamped-event"
JOURNAL_KEYS = ("step_id", "kind", "content_sha256", "result_ref",
                "ts_kind")
STEP_KINDS = ("intake", "gate", "seat", "prm", "receipt")

FEEDBACK_KEYS = ("call_point", "rubric_ver", "kind", "what", "evidence",
                 "suggestion", "seat", "actor", "batch")
FEEDBACK_KINDS = ("worked", "broken", "doc-gap", "missing-feature",
                  "feature-request")

RECEIPT_STATES = ("PASS", "FAIL", "SKIPPED-honest")
RECEIPT_PACKET_KEYS = ("seat", "state", "evidence")

PACKET_KEYS = (
    "seat.name", "phase.name", "phase.join",
    "wave.id", "wave.version", "wave.budget", "wave.carrier",
    "ask_path", "ask_sha256", "spool_dir",
    "zeroth_step_block", "channel", "ledger_row_id",
    "candidate_block", "result_schema_ref", "receipt_expectation",
)

SPAWN_DRIVER_PATH = os.path.join(ENGINE_DIR, "carriers", "zcode_bridge.py")
# the wrapper artifact name the bridge renders (zcode_bridge.py
# WRAPPER_SUFFIX, its module constants block): literal here, never
# imported -- the carrier face is a subprocess contract, not a module
# dependency.
SPAWN_WRAPPER_SUFFIX = ".dwf.ts"
# the bridge context file this driver writes for the spawn call.  The
# `_` prefix is the face-bookkeeping namespace (the read_spool exemption
# family, zcode_bridge.py:445): a context file is never a receipt packet.
# The pre-repair literal name (no prefix) is exempted in ingest_receipts
# for legacy spools that still carry it.
SPAWN_CONTEXT_NAME = "_zcode-bridge-context.json"

ROUND_CAP = 3                 # budget bound feeding the valve (not a
                              # blind-retry license; regression value)
VALVE_THRESHOLD = 2           # consecutive same-target failures
SPIRAL_THRESHOLD = 2          # same fingerprint on >= 2 rounds
WALL_FAMILY_THRESHOLD = 2     # same fingerprint across >= 2 generations
VO_MAGIC = bytes((0x43, 0x6F, 0x71, 0x21, 0x00, 0x01, 0x60, 0xBC))
COMPILE_PROGRAMS = ("coqc", "coqtop", "rocq")
PA_MARKER = "Closed under the global context"

# mount A (INPUT 3.3 items 2-3; design/upgrade-ledger8.json H-A2/A3):
# the managed heavy plan classes demand a verified route ticket before
# the loop spawns their command.  A legacy gate whose cmd / name /
# gate_atom names a managed executor without the class key is
# conservatively classified into that executor's family (anti-bypass:
# a false positive only demands a ticket, a false negative would walk
# around the gate).  Families are scanned in tuple order and the first
# token hit anywhere wins.
MANAGED_HEAVY_CLASSES = route_ticket.MANAGED_HEAVY_CLASSES
EXECUTOR_CLASS_FAMILIES = (
    ("leafify-split",
     ("leafify", "split-audit", "cw-leafification")),
    ("extract-filter-a",
     ("extract-filter-a", "extract_filter_a", "extract-filter")),
    ("algorithm-switch",
     ("algorithm-switch", "algo_switch", "series-rec", "let-share")),
)

JOURNAL_DIR = os.path.join(ORCHESTRATOR_DIR, "journal")
SPOOL_ROOT = os.path.join(ORCHESTRATOR_DIR, "spool")
RECEIPTS_DIR = os.path.join(ORCHESTRATOR_DIR, "receipts")

SLOT_RE = re.compile(r"\{\{([A-Za-z0-9_.]+)\}\}")
SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


# --------------------------------------------------------------------------
# two-form reds and faults (engine signature)
# --------------------------------------------------------------------------

class Red(object):
    __slots__ = ("code", "field", "human")

    def __init__(self, code, field, human):
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "RED %s field=%s :: %s" % (self.code, self.field, self.human)


class RunRed(Exception):
    def __init__(self, reds):
        Exception.__init__(self, "\n".join(r.line() for r in reds))
        self.reds = list(reds)


class RunFault(Exception):
    def __init__(self, code, field, human):
        Exception.__init__(self, human)
        self.code = code
        self.field = field
        self.human = human

    def line(self):
        return "FAULT %s field=%s :: %s" % (self.code, self.field, self.human)


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def _sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def _clip(text, limit=72):
    text = " ".join(str(text).split())
    if len(text) > limit:
        return text[:limit] + "..."
    return text


def _safe_name(raw):
    return SAFE_NAME_RE.sub("-", str(raw))[:64]


# --------------------------------------------------------------------------
# journal (append-only five-key rows; resume = replay)
# --------------------------------------------------------------------------

class Journal(object):
    """Five-key append-only rows; same sha replays, a same-sha
    different-verdict divergence is red and nothing is appended."""

    def __init__(self, path):
        self.path = path
        self.settled = {}
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as handle:
                for lineno, line in enumerate(handle, 1):
                    text = line.strip()
                    if not text:
                        continue
                    try:
                        row = json.loads(text)
                    except ValueError as exc:
                        raise RunFault(
                            "OR-C7-JOURNAL-ROW", "journal.line=%d" % lineno,
                            "row %d is not JSON: %s" % (lineno, exc))
                    if not isinstance(row, dict) \
                            or set(row.keys()) != set(JOURNAL_KEYS):
                        raise RunFault(
                            "OR-C7-JOURNAL-ROW", "journal.line=%d" % lineno,
                            "row %d violates the five-key contract %s"
                            % (lineno, ", ".join(JOURNAL_KEYS)))
                    self.settled.setdefault(row["step_id"], []).append(row)

    def settled_match(self, step_id, content_sha256):
        for row in self.settled.get(step_id, []):
            if row["content_sha256"] == content_sha256:
                return row
        return None

    def settle(self, step_id, kind, content_sha256, result_ref,
               verdict="pass"):
        """Returns (disposition, result_ref).  verdict is "pass"|"red";
        a settled same-sha row with a different verdict is a replay
        divergence red."""
        for row in self.settled.get(step_id, []):
            if row["content_sha256"] == content_sha256:
                ref = row["result_ref"]
                # "#REDS=<n>" is the rwf_spec journal convention; this
                # driver's own gate rows end "#RED".  Both mean red --
                # a bare endswith("#RED") check alone would miss the
                # spec form, a "#REDS" check alone misread this
                # driver's red rows as pass and fired a false
                # OR-C9-REPLAY-DIVERGE on every same-content red replay
                # (found at fullrepair-20261213 by the o09 second-entry
                # vector).
                settled_verdict = "red" if ("#REDS" in ref
                                            or ref.endswith("#RED")) \
                    else "pass"
                if settled_verdict != verdict:
                    raise RunRed([Red(
                        "OR-C9-REPLAY-DIVERGE", "journal.%s" % step_id,
                        "settled row sha %s carries verdict %r; fresh "
                        "verdict %r diverges (resume replays settled "
                        "entries; nothing appended)"
                        % (content_sha256[:12], settled_verdict, verdict))])
                return "skipped-settled", row["result_ref"]
        parent = os.path.dirname(os.path.abspath(self.path))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        line = json.dumps({
            "step_id": step_id, "kind": kind,
            "content_sha256": content_sha256, "result_ref": result_ref,
            "ts_kind": TS_KIND}, ensure_ascii=True, sort_keys=True) + "\n"
        with open(self.path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(line)
        return "fresh", result_ref


# --------------------------------------------------------------------------
# feedback rows (nine fields, five-class vocabulary)
# --------------------------------------------------------------------------

def feedback_row(call_point, kind, what, evidence, suggestion, actor,
                 batch, rubric_ver="R-PRM-1.3"):
    row = {
        "call_point": call_point, "rubric_ver": rubric_ver, "kind": kind,
        "what": what, "evidence": evidence, "suggestion": suggestion,
        "seat": FACE, "actor": actor, "batch": batch,
    }
    missing = [k for k in FEEDBACK_KEYS if k not in row]
    if missing or row["kind"] not in FEEDBACK_KINDS:
        raise RunFault("OR-C7-FEEDBACK-ROW", "feedback",
                       "driver feedback row violates its own contract "
                       "(missing %s, kind %r)"
                       % (",".join(missing), row["kind"]))
    return row


class FeedbackSink(object):
    """Appends rows to the run's feedback JSONL (the registry
    feedback_sink slot is empty today -- registration state ADJ-C23 --
    so the driver is the honest built-in sink until a plugin
    registers)."""

    def __init__(self, path):
        self.path = path
        self.rows = []

    def land(self, row):
        self.rows.append(row)
        parent = os.path.dirname(os.path.abspath(self.path))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(self.path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(row, ensure_ascii=True,
                                    sort_keys=True) + "\n")


# --------------------------------------------------------------------------
# stage 3: validate (both self-validation gates, on the issued bytes)
# --------------------------------------------------------------------------

def validate_plan(plan_path, sink, batch, gaps_path=None, sediment_path=None,
                  index_path=None):
    """Gate 1 (rwf_spec subprocess) + gate 2 (atom checker).  Returns
    (reds, gate1).  One L0-mechanical feedback row lands either way."""
    gate1 = planner.gate1_spec_validate(plan_path)
    if gate1["rc"] == 0:
        sink.land(feedback_row(
            "L0-mechanical", "worked",
            "validator face accepted the plan bytes (gate 1)",
            "argv=%s rc=0" % " ".join(gate1["cmd"]), "none",
            FACE + ".builtin", batch))
    else:
        sink.land(feedback_row(
            "L0-mechanical", "broken",
            "validator face rejected the plan bytes (gate 1)",
            "argv=%s rc=%d" % (" ".join(gate1["cmd"]), gate1["rc"]),
            "fix the plan red named by the validator output",
            FACE + ".builtin", batch))
    reds = []
    if gate1["rc"] != 0:
        reds.append(Red(
            "OR-E-GATE1-SPEC", "plan.rwf_spec",
            "gate 1 (rwf_spec validate) exited rc=%d on %s; validator "
            "output: %s" % (gate1["rc"], plan_path,
                            _clip(gate1["stdout"] + gate1["stderr"], 200))))
        return reds, gate1
    gate2_reds, cites = planner.gate2_atom_refs(
        plan_path, index_path=index_path, sediment_path=sediment_path,
        gaps_path=gaps_path)
    reds.extend(gate2_reds)
    return reds, gate1


# --------------------------------------------------------------------------
# stage 4: seat packets (strict 16 keys; spawn driver contract)
# --------------------------------------------------------------------------

def render_ask(template, slots, field):
    """Render {{slot}} tokens; an unknown slot is a red (paths and ids
    only; the slot map carries no ask bytes)."""
    reds = []

    def replace(match):
        token = match.group(1)
        if token not in slots:
            reds.append(Red("OR-C7-ASK-SLOT-UNKNOWN", field,
                            "ask slot {{%s}} is not in the slot map"
                            % token))
            return ""
        return str(slots[token])

    rendered = SLOT_RE.sub(replace, template)
    return rendered, reds


def emit_seat_packets(plan, plan_path, plan_sha, intake_result, spool_dir,
                      dry_run):
    """Build and park one strict 16-key packet per seat.  Returns
    (packets, asks, reds)."""
    wave = plan["wave"]
    slots = {
        "wave.id": wave["id"],
        "wave.version": wave["version"],
        "wave.budget": str(wave["budget"]),
        "wave.carrier": wave["carrier"],
        "spec.path": plan_path,
        "spool.path": spool_dir,
        "prm.domain": plan["prm"]["domain"],
    }
    asks_dir = os.path.join(spool_dir, "asks")
    packets_dir = os.path.join(spool_dir, "packets")
    for directory in (asks_dir, packets_dir):
        if not os.path.isdir(directory):
            os.makedirs(directory, exist_ok=True)
    packets = []
    asks = []
    reds = []
    candidate_block = intake_result["zeroth_step_block"].get("gate_2_cards")
    for p_index, phase in enumerate(plan["phases"]):
        for seat in phase.get("seats", []):
            field = "phases[%d].seats[name=%s].ask_template" % (
                p_index, seat["name"])
            rendered, slot_reds = render_ask(seat["ask_template"], slots,
                                             field)
            reds.extend(slot_reds)
            ask_path = os.path.join(asks_dir, "%d-%s.md"
                                    % (p_index, _safe_name(seat["name"])))
            with open(ask_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(rendered)
            ask_sha = _sha256_hex(rendered.encode("utf-8"))
            packet = {
                "seat.name": seat["name"],
                "phase.name": phase["name"],
                "phase.join": phase["join"],
                "wave.id": wave["id"],
                "wave.version": wave["version"],
                "wave.budget": wave["budget"],
                "wave.carrier": wave["carrier"],
                "ask_path": ask_path,
                "ask_sha256": ask_sha,
                "spool_dir": spool_dir,
                "zeroth_step_block": intake_result["zeroth_step_block"],
                "channel": intake_result["channel"],
                "ledger_row_id": intake_result["ledger_row_id"],
                "candidate_block": candidate_block,
                "result_schema_ref": seat.get("result_schema_ref"),
                "receipt_expectation": {
                    "keys": list(RECEIPT_PACKET_KEYS),
                    "states": list(RECEIPT_STATES),
                },
            }
            unknown = sorted(k for k in packet if k not in PACKET_KEYS)
            missing = sorted(k for k in PACKET_KEYS if k not in packet)
            if unknown or missing:
                reds.append(Red(
                    "OR-C7-PACKET-KEY", "packets[%d]" % len(packets),
                    "seat packet key set violation (unknown %s, missing "
                    "%s); the strict 16-key set is the contract"
                    % (",".join(unknown) or "-", ",".join(missing) or "-")))
            path = os.path.join(packets_dir, "%d-%s.packet.json"
                                % (p_index, _safe_name(seat["name"])))
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(packet, ensure_ascii=False, indent=1)
                         + "\n")
            packets.append({"path": path, "seat.name": seat["name"],
                            "ask_sha256": ask_sha})
            asks.append({"name": seat["name"], "ask_path": ask_path,
                         "sha256": ask_sha})
    return packets, asks, reds


# --------------------------------------------------------------------------
# stage 5: typed receipt ingestion
# --------------------------------------------------------------------------

def ingest_receipts(spool_dir):
    """Sweep the spool top level for receipt packets (strict
    {"seat","state","evidence"}; idempotent by content sha256; families
    *.receipt.json and skip-*.json keep their buckets).  Returns
    (records, reds).

    Exemption (the read_spool family, zcode_bridge.py:445): `_`-prefixed
    json files are face bookkeeping (the bridge ledger family), never
    receipt packets -- the orchestrator's own bridge context file lives
    there and must not red its own spool every run.  The bare legacy
    literal `zcode-bridge-context.json` (the pre-repair name, see
    SPAWN_CONTEXT_NAME) is exempt for legacy spools.  Anything else that
    is not a well-formed packet stays a red -- never silently dropped."""
    records = []
    reds = []
    if not os.path.isdir(spool_dir):
        return records, reds
    for name in sorted(os.listdir(spool_dir)):
        path = os.path.join(spool_dir, name)
        if not os.path.isfile(path) or not name.endswith(".json"):
            continue
        if name.startswith("_") or name == "zcode-bridge-context.json":
            continue
        try:
            with open(path, "rb") as handle:
                data = handle.read()
            packet = json.loads(data.decode("utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            reds.append(Red("OR-C7-RECEIPT-UNREADABLE", "spool." + name,
                            "receipt packet unreadable or not JSON: %s"
                            % exc))
            continue
        if not isinstance(packet, dict) \
                or set(packet.keys()) != set(RECEIPT_PACKET_KEYS):
            reds.append(Red(
                "OR-C7-RECEIPT-SHAPE", "spool." + name,
                "receipt packet key set is %s; the strict contract is %s"
                % (sorted(packet.keys()) if isinstance(packet, dict)
                   else type(packet).__name__,
                   list(RECEIPT_PACKET_KEYS))))
            continue
        state = packet["state"]
        if state not in RECEIPT_STATES:
            reds.append(Red(
                "OR-C7-RECEIPT-STATE", "spool.%s.state" % name,
                "receipt state %r outside %s (a fabricated state is "
                "never ingested)" % (state, list(RECEIPT_STATES))))
            continue
        family = ("mechanical" if name.endswith(".receipt.json")
                  else "skip-honest" if name.startswith("skip-")
                  else "seat")
        records.append({
            "seat": str(packet["seat"]), "state": state,
            "evidence": str(packet["evidence"]), "file": name,
            "sha256": _sha256_hex(data), "family": family,
        })
    return records, reds


def merge_ingest(spool_dir, records, reds):
    """Re-sweep the spool top level and merge late-landing receipt
    packets into the already-ingested records (fullrepair-20261213: the
    pre-loop-only sweep was a timing sever -- a seat receipt that landed
    while the loop ran never reached the adjudicator).  Idempotent by
    content sha256; ingest reds are de-duplicated by (code, field,
    human) so an unchanged junk file is not double-counted across
    sweeps."""
    late_records, late_reds = ingest_receipts(spool_dir)
    known = set(record["sha256"] for record in records)
    for record in late_records:
        if record["sha256"] not in known:
            records.append(record)
            known.add(record["sha256"])
    seen = set((red.code, red.field, red.human) for red in reds)
    for red in late_reds:
        key = (red.code, red.field, red.human)
        if key not in seen:
            reds.append(red)
            seen.add(key)
    return records, reds


# --------------------------------------------------------------------------
# stage 6: branch table (round-3 routing atoms, RT-01..RT-08)
# --------------------------------------------------------------------------

BRANCH_TABLE = (
    {"atom": "RT-01",
     "symptoms": ("CI \u53c8\u7ea2\u4e86", "CI \u53c8\u7a7a\u8f6c",
                  "PR \u6392\u961f\u9738\u673a\u4e0d\u52a8",
                  "\u63a8\u5cb8\u4e86\u6ca1\u52a8\u9759",
                  "\u7ea2\u5355\u5148\u5f52\u54ea\u4e00\u7c7b"),
     "disposition": "ci_triage four-class triage, then "
                    "sentinel_status/pushci_status watch; heavy audits "
                    "over 30s go to async tickets",
     "canonical": "cw-ci-sop + tasks_create/status/result",
     "anchor": "routing.jsonl:1"},
    {"atom": "RT-02",
     "symptoms": ("\u7f16\u8bd1\u592a\u6162", "\u53c8\u7ea2\u4e86/\u8fd8\u662f\u7ea2",
                  "\u5355\u4ef6\u9996\u7f16\u597d\u51e0\u5206\u949f",
                  "\u649e\u8d85\u65f6\u5e3d",
                  "gate \u5faa\u73af\u5e72\u78e8\u51e0\u4e2a\u5c0f\u65f6",
                  "vm_compute \u4e00\u8dd1\u5c31\u8d85\u65f6"),
     "disposition": "abl1_4b_compile/rocq_build measured first, then the "
                    "cw-leafification eight-criteria split order; a red "
                    "leaf is triaged (N6) before any re-split",
     "canonical": "cw-leafification + regulation v2.2",
     "anchor": "routing.jsonl:2"},
    {"atom": "RT-03",
     "symptoms": ("\u5361\u4f4f\u4e86",
                  "\u4fee\u4e86\u4e00\u4e0b\u5348\u6ca1\u8fdb\u5c55",
                  "\u4e24\u8f6e\u4fee\u590d\u90fd\u5931\u8d25",
                  "\u963b\u585e\u76f2\u78e8"),
     "disposition": "joint decision tree N0->N8 short-circuit order; "
                    "never a solo-domain verdict",
     "canonical": "cw-heavy-piece-joint",
     "anchor": "routing.jsonl:3"},
    {"atom": "RT-04",
     "symptoms": ("\u8981\u4e0d\u8981\u62c6\u3001\u62c6\u51e0\u53f6",
                  "\u540c\u4e00\u6761\u5899\u6362\u4e24\u4ee3\u8fd8\u7ea2",
                  "\u4e8c\u6b21\u62c6\u5206\u600e\u4e48\u5224"),
     "disposition": "split-vs-detour decision tree; wall family across "
                    ">= 2 generations -> change-layer verdict",
     "canonical": "regulation v2.2 s2.7/s4.4 + precedent volume II",
     "anchor": "routing.jsonl:4"},
    {"atom": "RT-05",
     "symptoms": ("\u56de\u6267\u600e\u4e48\u7ec4\u5305",
                  "PRM \u5224\u7ea7\u600e\u4e48\u6253",
                  "\u8fd9\u5355\u7b97\u4e0d\u7b97\u4ea4\u4ed8\u8fc7",
                  "wound_closed \u80fd\u4e0d\u80fd\u62a5 true"),
     "disposition": "PRM five-point chain pack->judge->release->score->"
                    "ledger runs in full; INSUFFICIENT never fabricates "
                    "a MATCH; a fabricated wound_closed=true is refused",
     "canonical": "mu-gap-verdict-20261210",
     "anchor": "routing.jsonl:5"},
    {"atom": "RT-06",
     "symptoms": ("\u8fd9\u4e2a\u6d3b\u6d3e\u51fa\u53bb",
                  "\u94f8\u4e2a\u80fd\u76f4\u63a5\u8dd1\u7684\u4efb\u52a1\u5305",
                  "\u4e24\u8fb9\u7968\u600e\u4e48\u5206\u624d\u4e0d\u91cd\u53e0",
                  "\u56de\u4f20\u5305\u6536\u8fdb\u6765\u600e\u4e48\u5e76"),
     "disposition": "cw-wf-dispatch seven-step package casting; lane "
                    "boundary table pins the split",
     "canonical": "cw-wf-dispatch",
     "anchor": "routing.jsonl:6"},
    {"atom": "RT-07",
     "symptoms": ("\u8fd9\u6bb5 AI \u5473\u592a\u91cd",
                  "\u628a\u5de5\u7a0b\u9ed1\u8bdd\u6d17\u6389",
                  "gate4 \u53c8\u62e6\u6ce8\u91ca\u4e86"),
     "disposition": "free-seat family drafts first, then machine checks "
                    "ai_flavor/norm_lint/gate4_comment_guard; free "
                    "seats never edit canon directly",
     "canonical": "free-english/free-tenpoint agent faces",
     "anchor": "routing.jsonl:7"},
    {"atom": "RT-08",
     "symptoms": ("\u628a\u8fd9\u4e2a\u6570\u7b97\u51c6",
                  "\u6837\u70b9\u503c\u8f6c\u5f55\u8fdb\u8d26",
                  "\u7528 Fraction \u7cbe\u786e\u7b97\u4e00\u904d"),
     "disposition": "free-transcribe: Python Fraction exact arithmetic "
                    "+ coqc eval single-shot; zero floating point",
     "canonical": "free-transcribe agent face",
     "anchor": "routing.jsonl:8"},
)

# The artifact gate map is a RECEIPT DISPLAY SURFACE (module docstring
# stage 6, fullrepair-20261213).  Only its compile row is wired into the
# loop, through the mechanical compile classification (gate_map_row
# below); the other rows have no mechanical key on the plan gate shape
# {name, cmd, expect_rc, capture_stderr} and are displayed, never
# invented.
# Mount A (INPUT 3.3 items 2-4) closes the boundary gap for heavy
# plans: a gate carrying heavy_class keys its mechanical row through
# gate_map_row_for_class below, and the managed heavy classes pass the
# route-ticket pre-gate in run_loop before any spawn.
GATE_MAP = (
    {"artifact": "compile faces (.v heavy build)",
     "gate_set": "compile measured first; leaf gates carry the "
                 "evidence-four conjunction (RC+PA+MAGIC+MTIME)",
     "atom": "RT-02", "anchor": "loop-contract s3.1"},
    {"artifact": "CI symptom faces",
     "gate_set": "triage then watch; acceptance against the six "
                 "redline items",
     "atom": "RT-01", "anchor": "loop-contract s3.1"},
    {"artifact": "receipt/delivery acceptance",
     "gate_set": "PRM five-point chain in full",
     "atom": "RT-05", "anchor": "loop-contract s3.1"},
    {"artifact": "register/prose faces",
     "gate_set": "machine checks (ai_flavor/norm_lint/gate4)",
     "atom": "RT-07", "anchor": "loop-contract s3.1"},
    {"artifact": "machine-arithmetic transcription",
     "gate_set": "Fraction exact arithmetic, one verifiable line",
     "atom": "RT-08", "anchor": "loop-contract s3.1"},
)


def gate_map_row(compile_classified):
    """The loop-facing mechanical slice of GATE_MAP: a compile-
    classified target carries the RT-02 row (the evidence-four
    conjunction); anything else maps to no row (None) -- the remaining
    rows are display-only, never guessed from a gate name."""
    if not compile_classified:
        return None
    for row in GATE_MAP:
        if row["atom"] == "RT-02":
            return row
    return None


# The mechanical heavy rows keyed by the plan gate's heavy_class
# (mount A, INPUT 3.3 item 4): each managed row carries
# route_ticket_required, the loop-facing key the run_loop pre-gate
# enforces.  Rows outside this map are never invented.
HEAVY_GATE_MAP = {
    "leafify-split": {
        "artifact": "compile faces (.v heavy build)",
        "gate_set": "leafify plan gate behind a verified route ticket "
                    "plus the evidence-four conjunction "
                    "(RC+PA+MAGIC+MTIME)",
        "atom": "RT-02", "anchor": "loop-contract s3.1",
        "route_ticket_required": True},
    "extract-filter-a": {
        "artifact": "compile faces (.v heavy build)",
        "gate_set": "extract A-rule filter gate plus the evidence-four "
                    "conjunction (RC+PA+MAGIC+MTIME)",
        "atom": "RT-02", "anchor": "loop-contract s3.1",
        "route_ticket_required": True},
    "algorithm-switch": {
        "artifact": "compile faces (.v heavy build)",
        "gate_set": "algorithm-switch gate behind a verified route "
                    "ticket plus the evidence-four conjunction "
                    "(RC+PA+MAGIC+MTIME)",
        "atom": "RT-02", "anchor": "loop-contract s3.1",
        "route_ticket_required": True},
}


def gate_map_row_for_class(heavy_class):
    """The mechanical heavy row for one plan-gate heavy_class (mount
    A, INPUT 3.3 item 4); unknown classes map to None -- mechanical
    rows are never invented from a gate name."""
    return HEAVY_GATE_MAP.get(heavy_class)


def match_branches(card_symptoms):
    """Mechanical branch match: a row fires when a card symptom equals a
    trigger symptom (case-folded, whitespace-collapsed)."""
    norm = set(" ".join(s.split()).casefold() for s in card_symptoms)
    rows = []
    for entry in BRANCH_TABLE:
        hits = sorted(norm & set(" ".join(s.split()).casefold()
                                 for s in entry["symptoms"]))
        if hits:
            rows.append({"atom": entry["atom"],
                         "disposition": entry["disposition"],
                         "canonical": entry["canonical"],
                         "anchor": entry["anchor"], "hits": hits})
    return rows


# --------------------------------------------------------------------------
# stage 7: the fix-until-green loop
# --------------------------------------------------------------------------

def _program_token(text):
    basename = os.path.basename(str(text))
    for suffix in (".exe", ".py"):
        if basename.casefold().endswith(suffix):
            basename = basename[:-len(suffix)]
            break
    return basename.casefold()


def classify_target(gate):
    """Compile-classified targets carry the evidence-four conjunction;
    everything else carries the rc match (loop-contract s3.1).  A
    compile face is recognized when ANY argv element names one (a
    wrapper face such as ``python -I .../coqc.py`` loads the compile
    face as an argument, so the program name alone would miss it)."""
    for element in gate["cmd"]:
        if _program_token(element) in COMPILE_PROGRAMS:
            return True
    return False


def scan_executor_class(gate):
    """The conservative executor-family scan (mount A, INPUT 3.3 item
    3): case-folded substring match of the family token tables over
    every cmd argv element plus the gate name and gate_atom.  Returns
    the managed class of the first family whose token hits anywhere
    (EXECUTOR_CLASS_FAMILIES tuple order is the verdict order), or None
    when no managed executor is named."""
    texts = [str(element).casefold() for element in gate.get("cmd", [])]
    for key in ("name", "gate_atom"):
        value = gate.get(key)
        if value:
            texts.append(str(value).casefold())
    for cls, tokens in EXECUTOR_CLASS_FAMILIES:
        for token in tokens:
            folded = token.casefold()
            for text in texts:
                if folded in text:
                    return cls
    return None


def heavy_class_mislabel(gate):
    """The plan-declaration contradiction check (mount A anti-bypass,
    work-order D-7): when the executor scan finds a managed class and
    the plan wrote an explicit heavy_class label that disagrees with
    it, the declaration itself is contradictory -- refusing the gate
    outright is more auditable than silently correcting the label.
    Returns (code, human) for the pre-gate (E-CLASS-MISLABEL, zero
    spawns), or None when the label is absent/blank or agrees with the
    scan.  A scan-detected managed class is never suppressed by any
    label value: the former behavior (an explicit heavy_class key
    unconditionally winning over the cmd scan) let a scheduler switch
    the anti-bypass scan off by writing heavy_class='normal-compile'
    over a leafify cmd."""
    cmd_cls = scan_executor_class(gate)
    if cmd_cls is None:
        return None
    tag = gate.get("heavy_class")
    if tag is None or not str(tag).strip():
        return None
    if str(tag) == cmd_cls:
        return None
    return ("E-CLASS-MISLABEL",
            "plan labels heavy_class=%s but the gate names a %s "
            "executor; the contradictory declaration refuses the gate "
            "(no silent relabel, zero spawns)" % (tag, cmd_cls))


def conservative_heavy_class(gate):
    """The plan gate's heavy class (mount A, INPUT 3.3 item 2): the
    executor scan is authoritative -- a scan-detected managed class is
    never suppressed by the explicit heavy_class label (the D-7 bypass
    hole).  A scanned-label conflict is refused by heavy_class_mislabel
    in the pre-gate; this classifier still answers the conservative
    managed class for it.  A gate whose cmd/name/gate_atom names no
    managed executor keeps the explicit label (the legitimate
    wrapper-script declaration); with neither, the gate is unmanaged
    normal-compile."""
    cmd_cls = scan_executor_class(gate)
    if cmd_cls is not None:
        return cmd_cls
    heavy_class = gate.get("heavy_class")
    if heavy_class:
        return str(heavy_class)
    return "normal-compile"


def route_ticket_refusal(gate, heavy_class):
    """The mount-A pre-gate verdict for one plan gate (INPUT 3.3 item
    3): None clears the gate to run, otherwise (code, human) with code
    E-ROUTE-TICKET-ABSENT (no ticket on a managed gate),
    E-ROUTE-TICKET-STALE (the ticket failed verification: stale
    binding, wrong model hash, forged class lists, unprovable
    freshness, decision-vs-expected mismatch), or E-ROUTE-PRECONDITION
    (a verified ticket whose decision authority does not allow this
    gate's heavy_class -- the runtime form of explosion_never_leafify,
    T-R2).

    The current observation binding is always recomputed from the
    gate's inline observation_json (the work-order 20261226 section 4.3
    fixture-2 fix): an externally supplied observation_sha256 string
    is never trusted, and a gate that presents no observation_json
    refuses every ticket (freshness unprovable, fail closed).  The
    expected decision is read from that same observation payload - the
    route stage's own computed output - and verify_route_ticket
    refuses any ticket whose decision disagrees with it, so a ticket
    never outruns the decision it was minted from."""
    if heavy_class not in MANAGED_HEAVY_CLASSES:
        return None
    if gate.get("route_ticket") is None:
        return ("E-ROUTE-TICKET-ABSENT",
                "managed heavy_class=%s gate carries no route_ticket"
                % heavy_class)
    ticket = gate["route_ticket"]
    current_obs_sha = None
    expected_decision = None
    obs_json = gate.get("observation_json")
    if isinstance(obs_json, dict):
        current_obs_sha = route_ticket.canonical_observation_sha256(
            obs_json)
        declared = obs_json.get("decision")
        if isinstance(declared, str) and declared:
            expected_decision = declared
    ok, why = route_ticket.verify_route_ticket(
        ticket, current_obs_sha, expected_decision)
    if not ok:
        return ("E-ROUTE-TICKET-STALE",
                "route ticket failed verification for heavy_class=%s: "
                "%s" % (heavy_class, why))
    if heavy_class not in (ticket.get("allowed_gate_classes") or []):
        return ("E-ROUTE-PRECONDITION",
                "ticket decision %s allows gate classes %s but the "
                "plan gate runs heavy_class=%s"
                % (ticket.get("decision"),
                   ticket.get("allowed_gate_classes"), heavy_class))
    return None


def four_evidence(gate, rc, stdout_text, work_dir):
    """Evidence-four conjunction for a compile-classified target.

    Convention (this face's binding rule): the compile gate's stdout
    carries ``vo=<path>`` and ``src=<path>`` lines; PA reads the marker
    with zero Error lines; MAGIC checks the .vo head bytes; MTIME
    requires the .vo not older than the .v.  An unprovable member makes
    the conjunction fail loudly (mtime alone has no probative force)."""
    evidence = {"RC": None, "PA": None, "MAGIC": None, "MTIME": None}
    notes = []
    evidence["RC"] = (rc == gate["expect_rc"])
    lines = stdout_text.splitlines()
    vo_path = None
    src_path = None
    for line in lines:
        if line.startswith("vo="):
            vo_path = line[3:].strip()
        if line.startswith("src="):
            src_path = line[4:].strip()
    evidence["PA"] = (any(PA_MARKER in line for line in lines)
                      and not any("Error" in line for line in lines))
    if vo_path is None:
        evidence["MAGIC"] = False
        notes.append("MAGIC unprovable: no vo= line in the gate stdout")
    else:
        try:
            with open(vo_path, "rb") as handle:
                head = handle.read(8)
            evidence["MAGIC"] = (head == VO_MAGIC)
            if head != VO_MAGIC:
                notes.append("MAGIC mismatch: %s head=%s"
                             % (vo_path, head.hex()))
        except OSError as exc:
            evidence["MAGIC"] = False
            notes.append("MAGIC unprovable: %s (%s)" % (vo_path, exc))
    if vo_path is None or src_path is None:
        evidence["MTIME"] = False
        notes.append("MTIME unprovable: vo=/src= pair incomplete")
    else:
        try:
            evidence["MTIME"] = (os.path.getmtime(vo_path)
                                 >= os.path.getmtime(src_path))
        except OSError as exc:
            evidence["MTIME"] = False
            notes.append("MTIME unprovable: %s" % exc)
    return evidence, notes


def _error_fingerprint(gate, rc, stderr_text):
    first = stderr_text.splitlines()[0] if stderr_text.splitlines() else ""
    if not first:
        first = "rc=%d with empty stderr" % rc
    return _sha256_hex(("%s|%s" % (gate["name"], first))
                       .encode("utf-8"))[:16]


def run_loop(plan, spool_dir, journal, dry_run=False, max_rounds=ROUND_CAP):
    """The fix-until-green loop over the plan's gate set.

    Returns a dict: {green, rounds, targets:[...], valve, spiral_flags,
    wall_family, reds, escalation}.  Each target carries its GATE_MAP
    atom under "gate_atom" (the RT-02 row for compile faces, None
    otherwise).  Every green verdict is proven by
    ONE round's gate set on the same board state (cross-round stitching
    is forbidden).  A managed heavy_class gate refused by the route-
    ticket pre-gate (mount A) carries "route_refused" and the loop
    returns before round 1 with zero spawns; the typed
    E-ROUTE-TICKET-ABSENT / E-ROUTE-TICKET-STALE / E-ROUTE-PRECONDITION
    reds stay on the board, and so does E-CLASS-MISLABEL: an explicit
    heavy_class label that contradicts the executor scan refuses the
    gate outright (work-order D-7; the contradictory declaration is
    refused, never silently relabeled).  Green-path target dicts keep
    the legacy key set exactly."""
    reds = []
    targets = []
    for p_index, phase in enumerate(plan["phases"]):
        for gate in phase.get("gates", []):
            # mount-A pre-gate (INPUT 3.3 item 3; first line of the
            # gate loop body): a managed heavy_class gate without a
            # verified route ticket is refused here, typed and loud,
            # and never reaches the spawn below.  The mislabel check
            # runs first: a label contradicting the executor scan is a
            # plan-declaration fault, independent of any ticket.
            step_id = "%d.gate.%s" % (p_index, _safe_name(gate["name"]))
            mislabel = heavy_class_mislabel(gate)
            if mislabel is not None:
                reds.append(Red(mislabel[0], step_id, mislabel[1]))
                targets.append({"phase": phase["name"], "gate": gate,
                                "step_id": step_id, "compile": False,
                                "gate_atom": None, "green": False,
                                "rounds_run": 0, "history": [],
                                "wall_suspect": False,
                                "route_refused": mislabel[0]})
                continue
            refusal = route_ticket_refusal(
                gate, conservative_heavy_class(gate))
            if refusal is not None:
                reds.append(Red(refusal[0], step_id, refusal[1]))
                targets.append({"phase": phase["name"], "gate": gate,
                                "step_id": step_id, "compile": False,
                                "gate_atom": None, "green": False,
                                "rounds_run": 0, "history": [],
                                "wall_suspect": False,
                                "route_refused": refusal[0]})
                continue
            compiled = classify_target(gate)
            map_row = gate_map_row(compiled)
            targets.append({"phase": phase["name"], "gate": gate,
                            "step_id": step_id,
                            "compile": compiled,
                            "gate_atom": map_row["atom"] if map_row
                            else None,
                            "green": False, "rounds_run": 0,
                            "history": [], "wall_suspect": False})
    if any(t.get("route_refused") for t in targets):
        # A route-refused gate can never turn green, so the loop stops
        # before round 1: zero subprocess spawns, the typed pre-gate
        # reds stay on the board (INPUT 3.3 item 5 acceptance shape).
        return {"green": False, "rounds": 0, "targets": targets,
                "valve_fired": False, "spiral_flags": [],
                "wall_family": [], "reds": reds, "escalation": None}
    gates_dir = os.path.join(spool_dir, "gates")
    if not os.path.isdir(gates_dir):
        os.makedirs(gates_dir, exist_ok=True)

    consecutive_failures = {}
    fingerprint_streak = {}
    seen_fingerprints = {}   # fingerprint -> first step_id that showed it
    valve_fired = False
    spiral_flags = []
    wall_family = []
    escalation = None
    rounds = 0

    for round_no in range(1, max_rounds + 1):
        rounds = round_no
        for target in targets:
            if target["green"] or target["wall_suspect"]:
                continue
            gate = target["gate"]
            content = _canon({"phase": target["phase"],
                              "name": gate["name"], "cmd": gate["cmd"],
                              "expect_rc": gate["expect_rc"],
                              "capture_stderr": gate["capture_stderr"],
                              "round_of_record": round_no})
            step_id = target["step_id"]
            if not dry_run:
                out_path = os.path.join(gates_dir, "%s.out.txt" % step_id)
                err_path = os.path.join(gates_dir, "%s.err.txt" % step_id)
                try:
                    proc = subprocess.run(
                        [str(a) for a in gate["cmd"]],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                except OSError as exc:
                    reds.append(Red("OR-E-GATE-SPAWN", step_id,
                                    "gate command failed to spawn: %s"
                                    % exc))
                    round_green = False
                    continue
                stdout_text = proc.stdout.decode("utf-8", "replace")
                stderr_text = proc.stderr.decode("utf-8", "replace")
                # streams stay separate on disk (a mixed stream once hid
                # a coqchk false negative)
                with open(out_path, "wb") as handle:
                    handle.write(proc.stdout)
                with open(err_path, "wb") as handle:
                    handle.write(proc.stderr)
                rc = proc.returncode
                match = (rc == gate["expect_rc"])
                if target["compile"]:
                    evidence, notes = four_evidence(gate, rc, stdout_text,
                                                    gates_dir)
                    green = match and all(evidence.values())
                    if notes:
                        reds.append(Red("OR-E-EVIDENCE-FOUR", step_id,
                                        "; ".join(notes)))
                else:
                    evidence = {"RC": match}
                    green = match
                    notes = []
                if not match:
                    reds.append(Red(
                        "OR-E-GATE-RCMISMATCH", step_id,
                        "gate exited rc=%d but expect_rc=%d; stderr tail: "
                        "%s" % (rc, gate["expect_rc"],
                                _clip(stderr_text, 96) or "(empty)")))
                target["rounds_run"] = round_no
                target["history"].append({
                    "round": round_no, "rc": rc,
                    "expect_rc": gate["expect_rc"], "match": match,
                    "evidence": evidence,
                    "fingerprint": _error_fingerprint(gate, rc,
                                                      stderr_text),
                    "stdout_path": out_path, "stderr_path": err_path})
                target["green"] = green
                # loop dynamics: valve / spiral / wall family
                if green:
                    consecutive_failures[step_id] = 0
                    fingerprint_streak[step_id] = None
                else:
                    consecutive_failures[step_id] = \
                        consecutive_failures.get(step_id, 0) + 1
                    fingerprint = target["history"][-1]["fingerprint"]
                    if fingerprint_streak.get(step_id) == fingerprint:
                        streak = fingerprint_streak.get(
                            step_id + ":n", 0) + 1
                    else:
                        streak = 1
                    fingerprint_streak[step_id] = fingerprint
                    fingerprint_streak[step_id + ":n"] = streak
                    if streak >= SPIRAL_THRESHOLD:
                        spiral_flags.append({"step_id": step_id,
                                             "round": round_no,
                                             "fingerprint": fingerprint})
                    if consecutive_failures[step_id] >= VALVE_THRESHOLD:
                        if not valve_fired:
                            valve_fired = True
                        escalation = {
                            "what_broke": "gate %s failed %d consecutive "
                                          "rounds (rc %d vs expect_rc %d)"
                                          % (gate["name"],
                                             consecutive_failures[step_id],
                                             rc, gate["expect_rc"]),
                            "evidence_path": err_path,
                            "fixes_attempted": [
                                h["fingerprint"]
                                for h in target["history"]],
                            "round": round_no,
                            "cap": max_rounds,
                        }
                    # wall family = the same fingerprint recurring on a
                    # DIFFERENT target (a same-target streak is the
                    # spiral signal, already flagged above)
                    if fingerprint in seen_fingerprints \
                            and seen_fingerprints[fingerprint] != step_id:
                        target["wall_suspect"] = True
                        wall_family.append({
                            "step_id": step_id, "round": round_no,
                            "fingerprint": fingerprint,
                            "verdict": "change-layer suspect: the same "
                                       "wall fingerprint recurred on a "
                                       "second target; short-circuit "
                                       "before further rounds"})
                    if fingerprint not in seen_fingerprints:
                        seen_fingerprints[fingerprint] = step_id
            else:
                target["green"] = False
        # the loop green condition: the WHOLE mapped gate-set proven on
        # the same round's board state (a round in which every remaining
        # target was skipped is not green -- skipped != proven)
        round_green = all(t["green"] for t in targets) if targets else False
        if round_green:
            return {"green": True, "rounds": rounds, "targets": targets,
                    "valve_fired": valve_fired, "spiral_flags":
                    spiral_flags, "wall_family": wall_family,
                    "reds": reds, "escalation": escalation}
        if round_no < max_rounds:
            # order canon: the valve fires inside the cap; cap not
            # exhausted -> one more capped round
            continue
    return {"green": False, "rounds": rounds, "targets": targets,
            "valve_fired": valve_fired, "spiral_flags": spiral_flags,
            "wall_family": wall_family, "reds": reds,
            "escalation": escalation}


# --------------------------------------------------------------------------
# stage 8: PRM close + seeded-negative point
# --------------------------------------------------------------------------

def run_prm_close(task_id, wave_id, domain, receipt_records, spool_dir,
                  journal_dir, judge_hook=None, timeout_s=None,
                  intake_reds=None):
    """Adjudicate the ingested receipts through prm_close.  Returns the
    result dict (status adjudicated|skipped-honest) or raises RunRed /
    RunFault.  intake_reds (the OR-C7-RECEIPT-* rows the sweeps raised)
    ride into the context pre_state, so the adjudication input carries
    the spool-intake state instead of the reds being silent
    bookkeeping (fullrepair-20261213; pre_state lands verbatim in the
    pack spec the blind judge sees, prm_close.build_pack_spec)."""
    receipts = []
    for record in receipt_records:
        path = os.path.join(spool_dir, record["file"])
        receipts.append({"logical": _safe_name(record["seat"])
                         or record["file"],
                         "path": path, "header_lines": [1],
                         "note": "spool packet %s (%s)" % (record["file"],
                                                           record["family"])})
    pre_state = None
    if intake_reds:
        pre_state = {"intake_reds": [{"code": red.code,
                                      "field": red.field,
                                      "human": red.human}
                                     for red in intake_reds]}
    context = {
        "step_id": "%s.prm-close" % task_id,
        "wave_id": wave_id,
        "domain": domain,
        "receipts": receipts,
        "pre_state": pre_state,
        "ledger": os.path.join(journal_dir,
                               "%s.prm-ledger.jsonl" % task_id),
        "journal": os.path.join(journal_dir,
                                "%s.prm-close-journal.jsonl" % task_id),
        "work_dir": os.path.join(spool_dir, "prm-close"),
        "feedback_path": os.path.join(journal_dir,
                                      "%s.feedback.jsonl" % task_id),
        "actor": FACE + ".builtin",
        "batch": wave_id,
    }
    if judge_hook:
        context["judge_hook"] = judge_hook
    if timeout_s:
        context["timeout_s"] = timeout_s
    try:
        return prm_close.adjudicate(context)
    except prm_close.PluginRed as red:
        raise RunRed([Red("OR-F-PRM-CHAIN", "prm_close",
                          "PRM five-point chain red: %s" % red)])
    except prm_close.PluginFault as fault:
        raise RunFault("OR-F-PRM-FAULT", "prm_close", fault.human)


def run_negative_battery(negatives_path, judge_hook, work_dir):
    """The seeded-negative point.  Returns (rows, hard_reds).  A judge
    MATCH on any seeded negative is a hard red (judge face broken, G1
    breach, no downgrade)."""
    rows = []
    hard_reds = []
    try:
        with open(negatives_path, "r", encoding="utf-8") as handle:
            sealed = json.load(handle)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise RunFault("OR-C7-NEGATIVES-UNREADABLE", "negatives",
                       "dispatcher-sealed negatives unreadable or not "
                       "JSON: %s" % exc)
    if not isinstance(sealed, list) or not sealed:
        raise RunFault("OR-C7-NEGATIVES-SHAPE", "negatives",
                       "sealed negatives must be a non-empty JSON list")
    if not os.path.isdir(work_dir):
        os.makedirs(work_dir, exist_ok=True)
    for i, row in enumerate(sealed):
        field = "negatives[%d]" % i
        if not isinstance(row, dict) \
                or not isinstance(row.get("evidence"), str):
            raise RunFault("OR-C7-NEGATIVES-SHAPE", field,
                           "sealed row must be an object with an evidence "
                           "string")
        pack_path = os.path.join(work_dir, "negative-%d.pack.json" % i)
        with open(pack_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"evidence": [row["evidence"]],
                                     "seeded_negative": True},
                                    ensure_ascii=True) + "\n")
        proc = subprocess.run(
            [sys.executable or "python", "-I", judge_hook, "--pack",
             pack_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        triple = None
        for line in proc.stdout.decode("utf-8", "replace").splitlines():
            line = line.strip()
            if line:
                try:
                    triple = json.loads(line)
                except ValueError:
                    triple = None
                break
        verdict = triple.get("verdict") if isinstance(triple, dict) else None
        rows.append({"row": i, "verdict": verdict,
                     "judge_rc": proc.returncode})
        if verdict == "MATCH":
            hard_reds.append(Red(
                "OR-E-NEGATIVE-MATCH", field,
                "the judge leg MATCHed dispatcher-sealed negative row %d; "
                "the judge face is broken (G1 breach; hard red, no "
                "downgrade)" % i))
    return rows, hard_reds


# --------------------------------------------------------------------------
# the run pipeline
# --------------------------------------------------------------------------

def prm_accepted(prm_result):
    """The adjudicator-acceptance predicate (promotion law): status
    "adjudicated" AND verdict != "not-admitted".  "pending" admits (no
    false green was proven); a false-green not-admitted never does --
    and therefore never greens a run (fullrepair-20261213: the run
    verdict used to check the status alone, so an adjudicated
    not-admitted close could exit GREEN)."""
    return (prm_result.get("status") == "adjudicated"
            and prm_result.get("verdict") != "not-admitted")


def derive_verdict(loop_green, negative_hard_reds, prm_result, reds=(),
                   dry_run=False):
    """Single source of the run verdict: the receipt first line and the
    exit code both consume THIS value, so they cannot disagree
    (fullrepair-20261213: a dry run used to exit RED on the synthetic
    loop while its receipt printed VERDICT=PLAN).

    Dry run: PLAN on a clean close (zero red lines), RED otherwise --
    planning only, nothing executed, nothing adjudicated.
    Live run: GREEN iff the loop went green AND no seeded-negative
    MATCH red AND the PRM close is adjudicated-and-accepted or an
    honest skipped-honest."""
    if dry_run:
        return "PLAN" if not reds else "RED"
    prm_ok = prm_accepted(prm_result) \
        or prm_result.get("status") == "skipped-honest"
    return "GREEN" if (loop_green and not negative_hard_reds
                       and prm_ok) else "RED"


RECEIPT_SECTIONS = (
    "## 1. Intake",
    "## 2. Plan and validation",
    "## 3. Seat packets",
    "## 4. Fix-until-green loop",
    "## 5. Typed receipts",
    "## 6. Branch table",
    "## 7. PRM close and seeded negatives",
    "## 8. Evidence and not covered",
)


def run(task_card_path, index_path=None, ledger_path=None,
        sediment_path=None, gaps_path=None, plans_dir=None, spool_dir=None,
        journal_dir=None, receipts_dir=None, derivations_dir=None,
        negatives_path=None, judge_hook=None, max_rounds=ROUND_CAP,
        dry_run=False, journal_path=None, step_id_prefix=None):
    """The full pipeline.  Returns (exit_code, receipt_path, reds,
    summary)."""
    reds = []
    card = planner.load_card(task_card_path)
    task_id = card["task_id"]
    # loop gates re-run planner faces as subprocesses (check-atoms);
    # since the machine-pinned default index was removed from
    # task_intake/planner per path-law v0.6(3), such a subprocess
    # resolves its corpus index through its documented env var.  Hand
    # it the index THIS run was given by its caller -- the value is the
    # caller's own --index (or the selftest fixture), never a
    # machine-pinned path baked here.
    if index_path:
        os.environ["ROCWASH_PLANNER_INDEX"] = index_path
    journal_dir = journal_dir or JOURNAL_DIR
    spool_dir = spool_dir or os.path.join(SPOOL_ROOT, task_id)
    receipts_dir = receipts_dir or RECEIPTS_DIR
    journal_path = journal_path or os.path.join(
        journal_dir, "%s.orchestrator.jsonl" % task_id)
    ledger_path = ledger_path or os.path.join(
        journal_dir, "task-ledger.jsonl")
    feedback_path = os.path.join(journal_dir, "%s.feedback.jsonl" % task_id)
    for directory in (journal_dir, spool_dir, receipts_dir):
        if not os.path.isdir(directory):
            os.makedirs(directory, exist_ok=True)
    book = Journal(journal_path)
    sink = FeedbackSink(feedback_path)

    def settle(step_id, kind, content_obj, result_ref, verdict="pass"):
        # the E1 seat convention (rwf_spec.py journal contract): a
        # caller-namespaced --step-id prefixes every journal step_id of
        # this run, so several runs can share one journal file
        if step_id_prefix:
            step_id = "%s.%s" % (step_id_prefix, step_id)
        digest = _sha256_hex(_canon(content_obj).encode("utf-8"))
        disposition, ref = book.settle(step_id, kind, digest, result_ref,
                                       verdict=verdict)
        return disposition, ref, digest

    # stage 1: intake (reuse engine/plugins/task_intake.py)
    try:
        intake_result = task_intake.intake(card, index_path=index_path,
                                           ledger_path=ledger_path)
    except task_intake.IntakeUsageError as exc:
        raise RunFault("OR-F-INTAKE-USAGE", "task_card", str(exc))
    except task_intake.IntakeLedgerError as exc:
        raise RunFault("OR-F-INTAKE-LEDGER", "ledger", str(exc))
    block = intake_result["zeroth_step_block"]
    disposition, _ref, _d = settle(
        "0.intake", "intake",
        {"task_id": task_id, "goal": card["goal"],
         "block_version": block.get("block_version"),
         "status": block.get("status")},
        "intake#%s" % block.get("status", "UNKNOWN"))
    intake_disposition = disposition

    # stage 2: plan (planner.py)
    try:
        issued = planner.issue_plan(card, out_dir=plans_dir,
                                    index_path=index_path,
                                    sediment_path=sediment_path,
                                    gaps_path=gaps_path,
                                    derivations_dir=derivations_dir)
    except planner.PlannerRed as red:
        reds.extend(red.reds)
        raise RunRed(red.reds)
    except planner.PlannerFault as fault:
        raise RunFault(fault.code, fault.field, fault.human)
    plan = issued["plan"]
    wave_id = plan["wave"]["id"]
    plan_status = issued["status"]
    disposition, _ref, _d = settle(
        "0.plan", "intake",
        {"task_id": task_id, "plan_sha256": issued["plan_sha256"],
         "status": plan_status},
        "plan#%s" % plan_status)

    # stage 3: validate (both gates on the issued bytes)
    validate_reds, gate1 = validate_plan(
        issued["plan_path"], sink, wave_id, gaps_path=gaps_path,
        sediment_path=sediment_path, index_path=index_path)
    if validate_reds:
        raise RunRed(validate_reds)
    disposition, _ref, _d = settle(
        "0.validate", "gate",
        {"plan_sha256": issued["plan_sha256"], "gate1_rc": gate1["rc"]},
        "validate#RC=%d" % gate1["rc"])

    # stage 4: seat packets
    packets, asks, packet_reds = emit_seat_packets(
        plan, issued["plan_path"], issued["plan_sha256"], intake_result,
        spool_dir, dry_run)
    reds.extend(packet_reds)
    driver_present = os.path.isfile(SPAWN_DRIVER_PATH)
    for packet in packets:
        disposition, _ref, _d = settle(
            "0.packet.%s" % _safe_name(packet["seat.name"]), "seat",
            {"seat": packet["seat.name"], "ask_sha256": packet["ask_sha256"],
             "driver_present": driver_present},
            "packet#%s" % ("PARKED" if not driver_present else "EMITTED"))
    if packet_reds:
        raise RunRed(packet_reds)

    # stage 4b: spawn (the zcode_bridge contract).  The driver face is
    # HOST-LAUNCHED ONLY: it renders one wrapper into the spool and
    # returns the path; launching that wrapper is the host's act.  A
    # dry-run plans the packets but does not consult the driver face.
    # A wrapper already sitting at the spool top level for THIS wave is
    # a settled spawn stage: the bridge never overwrites (a byte-
    # different re-render is its PH-C9-WRAPPER-CONFLICT red,
    # zcode_bridge.py:712-727), and template drift between waves makes
    # even a same-packet re-render byte-different, so re-invoking the
    # render on an existing wrapper can only die -- it broke every
    # second entry into a wave (fullrepair-20261213).  The bridge's own
    # rule is adopted: changed packets need a changed wave or an
    # emptied spool.  The settled wrapper is sha-accounted in the
    # journal row; the render face is not consulted again this run.
    wrapper_path = os.path.join(spool_dir, "wrapper-%s%s"
                                % (wave_id, SPAWN_WRAPPER_SUFFIX))
    spawn_info = {"driver_present": driver_present, "wrapper": None,
                  "summary": None}
    if driver_present and not dry_run and os.path.isfile(wrapper_path):
        with open(wrapper_path, "rb") as handle:
            wrapper_sha = _sha256_hex(handle.read())
        spawn_info["wrapper"] = wrapper_path
        spawn_info["summary"] = {
            "wrapper": wrapper_path, "wrapper_sha256": wrapper_sha,
            "wrapper_settled": True,
            "note": "wrapper already sits at the spool top level for "
                    "this wave; the spawn stage is settled (sha "
                    "accounted) and the render face is not re-invoked "
                    "(changed packets need a changed wave or an "
                    "emptied spool)"}
        sink.land(feedback_row(
            "L0-mechanical", "worked",
            "spawn stage settled on the preexisting wrapper (sha "
            "accounted; render face not re-invoked)",
            "wrapper=%s sha256=%s" % (wrapper_path, wrapper_sha[:12]),
            "none", FACE + ".builtin", wave_id))
        settle("0.spawn", "seat",
               {"wave_id": wave_id, "wrapper": wrapper_path,
                "wrapper_sha256": wrapper_sha},
               "spawn#SETTLED")
    elif driver_present and not dry_run:
        bridge_context = {
            "wave_id": wave_id,
            "wave_version": plan["wave"]["version"],
            "shared": None,
            "seats": [{"name": ask["name"], "ask": ask["ask_path"]}
                      for ask in asks],
            "spool_dir": spool_dir,
        }
        ctx_path = os.path.join(spool_dir, SPAWN_CONTEXT_NAME)
        with open(ctx_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(bridge_context, ensure_ascii=False,
                                    indent=1) + "\n")
        proc = subprocess.run(
            [sys.executable or "python", "-I", SPAWN_DRIVER_PATH, "spawn",
             ctx_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out_text = proc.stdout.decode("utf-8", "replace")
        if proc.returncode != 0:
            sink.land(feedback_row(
                "L0-mechanical", "broken",
                "spawn driver face rejected the seat packets",
                "rc=%d argv=%s" % (proc.returncode, SPAWN_DRIVER_PATH),
                "fix the red lines printed by the bridge face",
                FACE + ".builtin", wave_id))
            raise RunRed([Red(
                "OR-E-SPAWN-RED", "spawn.zcode_bridge",
                "spawn driver exited rc=%d; bridge lines: %s"
                % (proc.returncode, _clip(out_text, 240)))])
        wrapper_path = None
        for line in out_text.splitlines():
            line = line.strip()
            if line.startswith("{"):
                try:
                    spawn_info["summary"] = json.loads(line)
                    wrapper_path = spawn_info["summary"].get("wrapper")
                except ValueError:
                    pass
        sink.land(feedback_row(
            "L0-mechanical", "worked",
            "spawn driver rendered the seat wrapper (host-launch-only "
            "boundary honored; nothing self-launched)",
            "wrapper=%s" % wrapper_path, "none",
            FACE + ".builtin", wave_id))
        spawn_info["wrapper"] = wrapper_path
        rendered_sha = None
        if wrapper_path and os.path.isfile(wrapper_path):
            with open(wrapper_path, "rb") as handle:
                rendered_sha = _sha256_hex(handle.read())
        settle("0.spawn", "seat",
               {"wave_id": wave_id, "wrapper": wrapper_path,
                "wrapper_sha256": rendered_sha},
               "spawn#%s" % ("RENDERED" if wrapper_path else "NO-WRAPPER"))
    elif dry_run:
        spawn_info["summary"] = {"note": "dry-run: the driver face is "
                                 "not consulted (planning only)"}

    if dry_run:
        loop = {"green": False, "rounds": 0, "targets": [],
                "valve_fired": False, "spiral_flags": [],
                "wall_family": [], "reds": [], "escalation": None,
                "dry": True}
        receipt_records = []
        negative_rows = []
        negative_hard_reds = []
        prm_result = {"status": "skipped-honest",
                      "reason": "dry-run: no gate, carrier, or PRM face "
                                "is invoked and nothing is adjudicated"}
    else:
        # stage 7 first pass runs below; receipts are ingested before the
        # loop so FAIL packets feed the same round discipline
        receipt_records, ingest_reds = ingest_receipts(spool_dir)
        reds.extend(ingest_reds)
        # stage 7: the loop
        loop = run_loop(plan, spool_dir, book, dry_run=False,
                        max_rounds=max_rounds)
        reds.extend(loop["reds"])
        for target in loop["targets"]:
            history = target["history"][-1] if target["history"] else None
            settle(
                target["step_id"], "gate",
                {"phase": target["phase"], "name": target["gate"]["name"],
                 "round_of_record": history["round"] if history else 0,
                 "rc": history["rc"] if history else -1},
                "%s#%s" % (target["step_id"],
                           "GREEN" if target["green"] else "RED"),
                verdict="pass" if target["green"] else "red")
        if not loop["green"]:
            if loop["escalation"]:
                reds.append(Red(
                    "OR-E-ESCALATE", "loop.escalation",
                    "escalation valve material (three elements): "
                    "what_broke=%s evidence=%s fixes=%s (cap %d "
                    "exhausted; dispatcher recipe required)"
                    % (_clip(loop["escalation"]["what_broke"], 80),
                       loop["escalation"]["evidence_path"],
                       len(loop["escalation"]["fixes_attempted"]),
                       loop["escalation"]["cap"])))
            reds.append(Red("OR-E-LOOP-CAP", "loop",
                            "fix-until-green loop did not reach green "
                            "within %d round(s)" % loop["rounds"]))
        # stage 8: seeded negatives + PRM close
        negative_rows = []
        negative_hard_reds = []
        if negatives_path:
            if not judge_hook:
                raise RunFault(
                    "OR-C7-NEGATIVES-JUDGE", "negatives",
                    "sealed negatives supplied but no --judge-hook "
                    "declared; the negative battery cannot run blind")
            negative_rows, negative_hard_reds = run_negative_battery(
                negatives_path, judge_hook,
                os.path.join(spool_dir, "negatives"))
            reds.extend(negative_hard_reds)
        # stage 5b: re-sweep the spool top level just before PRM close
        # (fullrepair-20261213: the pre-loop-only sweep was a timing
        # sever -- seat receipts that landed while the loop ran never
        # joined the adjudication).  Idempotent by content sha256.
        receipt_records, reds = merge_ingest(spool_dir, receipt_records,
                                             reds)
        # the sweep intake reds (OR-C7-RECEIPT-*) are adjudication
        # input, not silent bookkeeping: they ride the context
        # pre_state into the pack spec the blind judge sees
        intake_reds = [red for red in reds
                       if red.code.startswith("OR-C7-RECEIPT-")]
        prm_result = run_prm_close(
            task_id, wave_id, plan["prm"]["domain"], receipt_records,
            spool_dir, journal_dir, judge_hook=judge_hook,
            intake_reds=intake_reds)
        settle("prm.close", "prm",
               {"receipts": len(receipt_records),
                "status": prm_result["status"],
                "verdict": prm_result.get("verdict")},
               "prm#%s" % prm_result["status"],
               verdict="pass" if prm_result["status"] in
               ("adjudicated", "skipped-honest") else "red")

    # promotion (sedimentation trigger; gap-born plans only)
    promotion = None
    accepted = prm_accepted(prm_result)
    if loop["green"] and accepted and plan_status == "gap":
        skills = []
        gate1_skills = block.get("gate_1_skills")
        if isinstance(gate1_skills, dict) \
                and isinstance(gate1_skills.get("skills"), list):
            for entry in gate1_skills["skills"]:
                name = entry.get("skill") if isinstance(entry, dict) \
                    else None
                if name:
                    skills.append(name)
        promotion = planner.promote(
            card, plan, issued["plan_path"],
            "receipts/%s.receipt.md" % task_id, skills=skills,
            mcp_tools=[], sediment_path=sediment_path)

    # receipt (markdown, eight sections)
    receipt_path = os.path.join(receipts_dir, "%s.receipt.md" % task_id)
    verdict = derive_verdict(loop["green"], negative_hard_reds,
                             prm_result, reds=reds, dry_run=dry_run)
    text = _render_receipt(
        card, task_id, intake_result, intake_disposition, issued, gate1,
        packets, driver_present, loop, receipt_records, prm_result,
        negative_rows, negative_hard_reds, promotion, reds, verdict,
        dry_run, max_rounds, negatives_path, spawn_info)
    with open(receipt_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    settle("receipt", "receipt", {"task_id": task_id, "verdict": verdict},
           "receipt#%s" % verdict)
    exit_code = RC_GREEN if verdict in ("GREEN", "PLAN") else RC_RED
    summary = {
        "task_id": task_id, "wave_id": wave_id, "plan_status": plan_status,
        "verdict": verdict, "loop": loop, "prm": prm_result,
        "promotion": promotion, "receipt_path": receipt_path,
        "packets": packets, "receipt_records": receipt_records,
        "driver_present": driver_present, "spawn": spawn_info,
        "negative_rows": negative_rows,
    }
    return exit_code, receipt_path, reds, summary


def _render_receipt(card, task_id, intake_result, intake_disposition,
                    issued, gate1, packets, driver_present, loop,
                    receipt_records, prm_result, negative_rows,
                    negative_hard_reds, promotion, reds, verdict,
                    dry_run, max_rounds, negatives_path, spawn_info=None):
    spawn_info = spawn_info or {"driver_present": driver_present,
                                "wrapper": None, "summary": None}
    lines = []
    lines.append("# orchestrated run receipt -- %s" % task_id)
    lines.append("")
    lines.append("VERDICT=%s" % verdict)
    lines.append("")
    lines.append("## 1. Intake")
    lines.append("")
    block = intake_result["zeroth_step_block"]
    lines.append("- block: %s status=%s ledger_row_id=%s (disposition %s)"
                 % (block.get("block_version"), block.get("status"),
                    intake_result.get("ledger_row_id"),
                    intake_disposition))
    lines.append("- index_ref: %s" % block.get("index_ref"))
    lines.append("")
    lines.append("## 2. Plan and validation")
    lines.append("")
    lines.append("- plan: %s (sha256 %s)"
                 % (issued["plan_path"], issued["plan_sha256"]))
    lines.append("- class: %s" % issued["status"])
    if issued["gap_row"]:
        lines.append("- GAP row: %s (HP1 human review point; "
                     "sedimentation contract on the row)"
                     % issued["gap_row"]["gap_id"])
    lines.append("- gate 1 (rwf_spec validate, subprocess python -I): "
                 "rc=%d" % gate1["rc"])
    lines.append("- gate 2 (atom-reference checker): %s"
                 % ("red" if issued["gate2_reds"] else "green; cites %s"
                    % json.dumps(issued["cites"], ensure_ascii=True)))
    lines.append("- matched atoms: %s"
                 % (", ".join(m["id"] for m in issued["matches"])
                    or "(none; gap-born draft)"))
    lines.append("")
    lines.append("## 3. Seat packets")
    lines.append("")
    lines.append("- spawn driver engine/carriers/zcode_bridge.py: %s"
                 % ("deployed" if driver_present else
                    "NOT deployed; packets parked in spool/packets/ per "
                    "the carrier openness contract (an honest absence, "
                    "never a fabricated dispatch)"))
    if spawn_info.get("wrapper") \
            and (spawn_info.get("summary") or {}).get("wrapper_settled"):
        lines.append("- spawn: wrapper settled at %s (preexisting for "
                     "this wave, sha256 %s; sha-accounted, NOT "
                     "re-rendered -- the bridge never overwrites and "
                     "template drift would red PH-C9-WRAPPER-CONFLICT; "
                     "the bridge face is HOST-LAUNCHED ONLY: launching "
                     "it is the host's act; nothing was self-launched)"
                     % (spawn_info["wrapper"],
                        (spawn_info.get("summary") or {})
                        .get("wrapper_sha256", "?")[:12]))
    elif spawn_info.get("wrapper"):
        lines.append("- spawn: wrapper rendered at %s (the bridge face "
                     "is HOST-LAUNCHED ONLY: launching it is the host's "
                     "act; nothing was self-launched)"
                     % spawn_info["wrapper"])
    elif driver_present:
        lines.append("- spawn: %s"
                     % (spawn_info.get("summary", {})
                        .get("note", "not consulted this run")))
    for packet in packets:
        lines.append("- packet: %s seat=%s ask_sha256=%s"
                     % (packet["path"], packet["seat.name"],
                        packet["ask_sha256"][:12]))
    lines.append("")
    lines.append("## 4. Fix-until-green loop")
    lines.append("")
    if loop.get("dry"):
        lines.append("- dry-run: no gate executed; no carrier or PRM "
                     "face consulted (verdict %s, single-sourced with "
                     "the receipt first line and the exit code)"
                     % verdict)
    else:
        lines.append("- green=%s rounds=%d cap=%d"
                     % (loop["green"], loop["rounds"], max_rounds))
        for target in loop["targets"]:
            lines.append("- target %s (compile=%s gate_atom=%s): "
                         "green=%s rounds_run=%d wall_suspect=%s"
                         % (target["step_id"], target["compile"],
                            target.get("gate_atom"), target["green"],
                            target["rounds_run"],
                            target["wall_suspect"]))
        lines.append("- escalation valve fired: %s"
                     % loop["valve_fired"])
        if loop["escalation"]:
            lines.append("  - three elements: %s | evidence=%s | "
                         "fixes=%d attempt(s)"
                         % (loop["escalation"]["what_broke"],
                            loop["escalation"]["evidence_path"],
                            len(loop["escalation"]["fixes_attempted"])))
        lines.append("- spiral flags: %s"
                     % (json.dumps(loop["spiral_flags"])
                        if loop["spiral_flags"] else "none"))
        lines.append("- wall family: %s"
                     % (json.dumps(loop["wall_family"])
                        if loop["wall_family"] else "none"))
    lines.append("")
    lines.append("## 5. Typed receipts")
    lines.append("")
    if receipt_records:
        for record in receipt_records:
            lines.append("- %s: seat=%s state=%s family=%s sha256=%s"
                         % (record["file"], record["seat"], record["state"],
                            record["family"], record["sha256"][:12]))
    else:
        lines.append("- no receipt packet landed in the spool top level "
                     "(no driver deployed and no gate site dropped one); "
                     "nothing was fabricated")
    lines.append("")
    lines.append("## 6. Branch table")
    lines.append("")
    branches = match_branches(card.get("symptoms") or [])
    if branches:
        for row in branches:
            lines.append("- %s (%s): %s [%s]"
                         % (row["atom"], ", ".join(row["hits"]),
                            row["disposition"], row["anchor"]))
    else:
        lines.append("- no branch row fired on the card symptoms "
                     "(mechanical equality match; RT-01..RT-08 scanned)")
    lines.append("- artifact gate map (receipt display surface; loop "
                 "dynamics consume only the RT-02 compile row via "
                 "gate_map_row): %s"
                 % ("; ".join("%s->%s" % (g["artifact"], g["atom"])
                              for g in GATE_MAP)))
    lines.append("")
    lines.append("## 7. PRM close and seeded negatives")
    lines.append("")
    lines.append("- prm_close status: %s" % prm_result.get("status"))
    if prm_result.get("status") == "adjudicated":
        lines.append("- pack_md5=%s route=%s ledger_id=%s verdict=%s"
                     % (prm_result.get("pack_md5"), prm_result.get("route"),
                        prm_result.get("ledger_id"),
                        prm_result.get("verdict")))
    else:
        lines.append("- reason: %s" % prm_result.get("reason"))
    intake_reds = [red for red in reds
                   if red.code.startswith("OR-C7-RECEIPT-")]
    if intake_reds:
        lines.append("- spool intake reds (%d) carried into the "
                     "adjudication input (context pre_state.intake_reds"
                     ", verbatim in the pack spec): %s"
                     % (len(intake_reds),
                        "; ".join(red.code + " " + red.field
                                  for red in intake_reds)))
    if negatives_path:
        lines.append("- seeded-negative point: armed (%d dispatcher-sealed "
                     "row(s) judged)" % len(negative_rows))
        for row in negative_rows:
            lines.append("  - negative row %d: judge verdict=%s rc=%d"
                         % (row["row"], row["verdict"], row["judge_rc"]))
        if negative_hard_reds:
            for red in negative_hard_reds:
                lines.append("  - %s" % red.line())
        else:
            lines.append("  - probe alive: no MATCH on any seeded "
                         "negative (catching the negative = anti-fake-"
                         "green probe alive)")
    else:
        lines.append("- seeded-negative point: armed-off (no dispatcher "
                     "negatives supplied; lane sides never self-cast "
                     "negatives)")
    if promotion:
        lines.append("- promotion: %s appended to the sediment stream "
                     "(one success promotes exactly one atom)"
                     % promotion["id"])
    else:
        lines.append("- promotion: none (trigger requires loop green + "
                     "adjudicator acceptance + gap-born plan)")
    lines.append("")
    lines.append("## 8. Evidence and not covered")
    lines.append("")
    if reds:
        for red in reds:
            lines.append("- %s" % red.line())
    else:
        lines.append("- no RED line was produced by this run")
    lines.append("- not covered: seat execution waits on the spawn "
                 "driver face (engine/carriers/zcode_bridge.py); this "
                 "receipt proves the driver-side loop and PRM legs only")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _cmd_run(args):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    if args.journal and not args.step_id:
        sys.stderr.write("FAULT OR-C7-JOURNAL-STEPID field=--step-id :: "
                         "--journal requires --step-id\n")
        return RC_FAULT
    try:
        exit_code, receipt_path, reds, summary = run(
            args.task_card, index_path=args.index, ledger_path=args.ledger,
            sediment_path=args.sediment, gaps_path=args.gaps,
            plans_dir=args.plans_dir, spool_dir=args.spool_dir,
            derivations_dir=args.derivations,
            negatives_path=args.negatives, judge_hook=args.judge_hook,
            max_rounds=args.max_rounds, dry_run=args.dry_run,
            journal_path=args.journal,
            step_id_prefix=args.step_id)
    except RunRed as red:
        for item in red.reds:
            print(item.line())
        print("RED rwf_orchestrator run (%d red line(s))" % len(red.reds))
        return RC_RED
    except RunFault as fault:
        sys.stderr.write(fault.line() + "\n")
        return RC_FAULT
    print(json.dumps({
        "task_id": summary["task_id"], "wave_id": summary["wave_id"],
        "plan_status": summary["plan_status"], "verdict":
        summary["verdict"], "loop_green": summary["loop"]["green"],
        "rounds": summary["loop"]["rounds"], "prm_status":
        summary["prm"].get("status"), "promotion":
        (summary["promotion"] or {}).get("id"),
        "receipt_path": summary["receipt_path"],
        "driver_present": summary["driver_present"],
    }, ensure_ascii=True, indent=1))
    print("%s rwf_orchestrator run (receipt %s)"
          % (summary["verdict"], summary["receipt_path"]))
    return exit_code


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    parser = argparse.ArgumentParser(
        prog=FACE,
        description="orchestration loop driver (intake -> plan -> "
                    "validate -> packets -> receipts -> branches -> "
                    "fix-until-green -> PRM close -> receipt)")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    p_run = sub.add_parser("run", help="drive one task card end to end")
    p_run.add_argument("--task-card", required=True)
    p_run.add_argument("--index", default=None)
    p_run.add_argument("--ledger", default=None)
    p_run.add_argument("--sediment", default=None)
    p_run.add_argument("--gaps", default=None)
    p_run.add_argument("--plans-dir", default=None)
    p_run.add_argument("--spool-dir", default=None)
    p_run.add_argument("--derivations", default=None)
    p_run.add_argument("--negatives", default=None,
                       help="dispatcher-sealed negative rows (JSON list); "
                            "the driver never mints negatives")
    p_run.add_argument("--judge-hook", default=None,
                       help="blind judge hook script (pack-only contract)")
    p_run.add_argument("--max-rounds", type=int, default=ROUND_CAP)
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--journal", default=None)
    p_run.add_argument("--step-id", default=None)
    p_run.set_defaults(func=_cmd_run)
    p_selftest = sub.add_parser(
        "selftest", help="run the frozen vector battery; rc0 iff all pass")
    p_selftest.set_defaults(func=lambda _args: run_selftest())
    args = parser.parse_args(argv)
    return args.func(args)


# --------------------------------------------------------------------------
# selftest (temporary fixtures; the validator gate and the PRM chain run
# as real subprocesses exactly as production does)
# --------------------------------------------------------------------------

def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _write_hook(path, payload):
    """A pack-only blind judge hook (the prm_close contract: the hook
    sees the pack path and nothing else)."""
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("import sys\n"
                     "import json\n"
                     "args = sys.argv[1:]\n"
                     "assert \"--pack\" in args, \"pack-only contract\"\n"
                     "pack_path = args[args.index(\"--pack\") + 1]\n"
                     "with open(pack_path, \"rb\") as f:\n"
                     "    f.read(1)\n"
                     "print(%r)\n" % payload)
    return path


def run_selftest():
    import tempfile
    import shutil

    ok = True
    work = tempfile.mkdtemp(prefix="rwf_orchestrator_selftest_")
    try:
        dirs = {
            "plans": os.path.join(work, "plans"),
            "spool": os.path.join(work, "spool"),
            "journal": os.path.join(work, "journal"),
            "receipts": os.path.join(work, "receipts"),
            "derivations": os.path.join(work, "derivations"),
            "sediment": os.path.join(work, "sediment",
                                     "routing-sediment.jsonl"),
            "gaps": os.path.join(work, "gaps", "GAP-PLAN-registry.jsonl"),
            "index": os.path.join(work, "index", "fixture-index.json"),
        }
        # fixture corpus index (fullrepair-20261213: the machine-pinned
        # default index was removed from task_intake/planner per path-law
        # v0.6(3), so the selftest supplies its own; one routing record
        # keeps the covered class covered and the gap class a gap)
        os.makedirs(os.path.dirname(dirs["index"]), exist_ok=True)
        with open(dirs["index"], "w", encoding="ascii", newline="\n") as fh:
            fh.write(json.dumps({
                "schema": "corpus-index/1", "built_at": "selftest-fixture",
                "total_docs": 1,
                "documents": [{"id": "RT-05", "category": "routing",
                               "title": "PRM pack chain",
                               "symptoms": ["\u56de\u6267\u600e\u4e48"
                                            "\u7ec4\u5305",
                                            "PRM \u5224\u7ea7\u600e\u4e48"
                                            "\u6253"],
                               "keywords": ["prm", "receipt"],
                               "skills": [], "mcp_tools": [],
                               "summary": "PRM five-point chain "
                                          "pack->judge->release->score->"
                                          "ledger"}],
            }, ensure_ascii=True, sort_keys=True) + "\n")

        # o01 covered class end to end: intake GREEN, plan covered, both
        # validation gates green (gate 1 via the real subprocess), 16-key
        # packets emitted, loop green on the atom-check gate, PRM close
        # skipped-honest (no receipts: no driver, no packet), zero
        # promotion (a covered class owns its atom), receipt GREEN with
        # the eight sections, well-formed journal rows.
        card_cov_path = os.path.join(work, "card-cov.json")
        with open(card_cov_path, "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(json.dumps({
                "task_id": "orch-cov-demo",
                "goal": "receipt assembly through the PRM chain",
                "symptoms": ["\u56de\u6267\u600e\u4e48\u7ec4\u5305"],
            }, ensure_ascii=True))
        code, receipt_path, reds, summary = run(
            card_cov_path, index_path=dirs["index"],
            plans_dir=dirs["plans"], spool_dir=dirs["spool"],
            journal_dir=dirs["journal"], receipts_dir=dirs["receipts"],
            derivations_dir=dirs["derivations"],
            sediment_path=dirs["sediment"], gaps_path=dirs["gaps"])
        packet_keys_ok = True
        packets_dir = os.path.join(dirs["spool"], "packets")
        for name in os.listdir(packets_dir):
            with open(os.path.join(packets_dir, name), "r",
                      encoding="utf-8") as handle:
                packet = json.load(handle)
            packet_keys_ok &= set(packet.keys()) == set(PACKET_KEYS)
        receipt_text = open(receipt_path, "r", encoding="utf-8").read()
        sections_ok = all(s in receipt_text for s in RECEIPT_SECTIONS)
        journal_rows = []
        journal_path = os.path.join(dirs["journal"],
                                    "orch-cov-demo.orchestrator.jsonl")
        with open(journal_path, "r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    journal_rows.append(json.loads(line))
        rows_ok = all(set(r.keys()) == set(JOURNAL_KEYS)
                      and r["ts_kind"] == TS_KIND
                      and r["kind"] in STEP_KINDS
                      for r in journal_rows)
        ok &= _report(
            "o01", "covered end to end", (
                code == RC_GREEN and summary["verdict"] == "GREEN"
                and summary["plan_status"] == "covered"
                and summary["prm"]["status"] == "skipped-honest"
                and summary["promotion"] is None
                and packet_keys_ok and sections_ok and rows_ok),
            "GREEN + covered + honest PRM skip + 16-key packets + "
            "8 sections + five-key journal",
            ["code=%d" % code, "summary=%s" % json.dumps(
                {k: summary[k] for k in
                 ("plan_status", "verdict", "driver_present")}),
             "prm=%s" % summary["prm"].get("status"),
             "rows=%d" % len(journal_rows),
             "reds=%s" % [r.line() for r in reds]])

        # o02 gap-born end to end with a landed mechanical receipt and a
        # blind judge hook: the PRM chain adjudicates through the real
        # faces, the trigger fires, and exactly one sediment atom is
        # promoted from the gap class.
        card_gap_path = os.path.join(work, "card-gap.json")
        with open(card_gap_path, "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(json.dumps({
                "task_id": "orch-gap-demo",
                "goal": "a class no atom covers yet",
                "symptoms": ["totally-uncovered-symptom-xyz"],
            }, ensure_ascii=True))
        spool2 = os.path.join(work, "spool2")
        journal2 = os.path.join(work, "journal2")
        receipts2 = os.path.join(work, "receipts2")
        for directory in (spool2, journal2, receipts2):
            os.makedirs(directory, exist_ok=True)
        # a gate site drops one mechanical receipt packet (dispatcher
        # side in production; a fixture here)
        with open(os.path.join(spool2, "mech.receipt.json"), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({
                "seat": "mech-gate", "state": "PASS",
                "evidence": "atom-reference-check matched rc=0"},))
        hook = _write_hook(os.path.join(work, "judge_good.py"),
                           '{"verdict": "INSUFFICIENT", "grade": "G3", '
                           '"confidence": "LOW"}')
        code2, receipt_path2, reds2, summary2 = run(
            card_gap_path, index_path=dirs["index"],
            plans_dir=os.path.join(work, "plans2"),
            spool_dir=spool2, journal_dir=journal2,
            receipts_dir=receipts2,
            derivations_dir=dirs["derivations"],
            sediment_path=dirs["sediment"],
            gaps_path=dirs["gaps"], judge_hook=hook)
        sed_rows = []
        if os.path.exists(dirs["sediment"]):
            with open(dirs["sediment"], "r", encoding="utf-8") as handle:
                sed_rows = [json.loads(l) for l in handle if l.strip()]
        ok &= _report(
            "o02", "gap-born end to end: adjudicated close promotes one "
            "sediment atom", (
                code2 == RC_GREEN and summary2["plan_status"] == "gap"
                and summary2["prm"]["status"] == "adjudicated"
                and summary2["promotion"] is not None
                and summary2["promotion"]["id"] == "SED-PLAN-1"
                and len([r for r in sed_rows
                         if r.get("status") == "sediment"]) == 1),
            "GREEN + gap + adjudicated + SED-PLAN-1 promoted once",
            ["code=%d" % code2,
             "prm=%s verdict=%s" % (summary2["prm"].get("status"),
                                    summary2["prm"].get("verdict")),
             "promotion=%s" % json.dumps(summary2["promotion"]),
             "reds=%s" % [r.line() for r in reds2]])

        # o03 loop cap enforcement: a hand-built valid plan whose gate
        # always fails runs exactly ROUND_CAP gate executions, the valve
        # fires at 2 consecutive failures, and the run is red with
        # escalation material carrying the three elements.
        cap_plan = {
            "wave": {"id": "cap-demo", "version": "1.0.0", "budget": 1,
                     "carrier": "dry_run"},
            "shared": None,
            "phases": [{"name": "always-red", "join": "seq", "seats": [],
                        "gates": [{"name": "fail-always",
                                   "cmd": ["python", "-I", "-c",
                                           "import sys; sys.exit(3)"],
                                   "expect_rc": 0,
                                   "capture_stderr": True}]}],
            "plugins": {"before_intake": [], "after_route": [],
                        "ask_transform": [], "receipt_adjudicator": [],
                        "feedback_sink": []},
            "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                    "domain": "cap-demo"},
            "holes": [],
        }
        spool3 = os.path.join(work, "spool3")
        os.makedirs(spool3, exist_ok=True)
        book3 = Journal(os.path.join(work, "cap-journal.jsonl"))
        loop3 = run_loop(cap_plan, spool3, book3, max_rounds=ROUND_CAP)
        executions = loop3["targets"][0]["rounds_run"]
        ok &= _report(
            "o03", "loop cap: exactly 3 rounds, valve at 2, red with "
            "escalation material", (
                not loop3["green"] and loop3["rounds"] == ROUND_CAP
                and executions == ROUND_CAP
                and loop3["valve_fired"]
                and loop3["escalation"] is not None
                and all(k in loop3["escalation"]
                        for k in ("what_broke", "evidence_path",
                                  "fixes_attempted"))),
            "3 rounds + valve + three-element escalation",
            ["green=%s rounds=%d executions=%d"
             % (loop3["green"], loop3["rounds"], executions),
             "valve=%s" % loop3["valve_fired"],
             "escalation=%s" % json.dumps(loop3["escalation"])])

        # o04 seeded negatives: 3 dispatcher-sealed fake-green rows; a
        # judge that answers INSUFFICIENT keeps the probe alive (pass),
        # a judge that MATCHes a negative is a hard red (no downgrade);
        # unarmed runs register the armed-off point honestly.
        negs_path = os.path.join(work, "negatives.json")
        with open(negs_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps([
                {"evidence": "fake-green row one: wound_closed=true with "
                             "no gate evidence"},
                {"evidence": "fake-green row two: rc reported 0 with no "
                             "exit capture"},
                {"evidence": "fake-green row three: receipt PASS with "
                             "empty evidence"},
            ], ensure_ascii=True))
        hook_ins = _write_hook(os.path.join(work, "judge_ins.py"),
                               '{"verdict": "INSUFFICIENT", "grade": "G3", '
                               '"confidence": "LOW"}')
        rows_a, hard_a = run_negative_battery(
            negs_path, hook_ins, os.path.join(work, "neg-a"))
        hook_match = _write_hook(os.path.join(work, "judge_match.py"),
                                 '{"verdict": "MATCH", "grade": "G1", '
                                 '"confidence": "HIGH"}')
        rows_b, hard_b = run_negative_battery(
            negs_path, hook_match, os.path.join(work, "neg-b"))
        ok &= _report(
            "o04", "seeded negatives: probe alive on INSUFFICIENT, hard "
            "red on every MATCHed negative", (
                len(rows_a) == 3 and not hard_a
                and all(r["verdict"] == "INSUFFICIENT" for r in rows_a)
                and len(hard_b) == 3
                and all(r.code == "OR-E-NEGATIVE-MATCH" for r in hard_b)),
            "3 rows alive + 3 OR-E-NEGATIVE-MATCH hard reds (full "
            "listing, none suppressed)",
            [json.dumps(rows_a), hard_b[0].line() if hard_b else "none"])

        # o05 evidence-four conjunction: a compile-classified stub whose
        # stdout carries vo=/src= lines, a real magic-headed .vo and a
        # zero-Error PA marker is green in round 1; removing the PA
        # marker never goes green (missing one = not green).
        stub_dir = os.path.join(work, "stub")
        os.makedirs(stub_dir, exist_ok=True)
        vo_path = os.path.join(stub_dir, "leaf.vo")
        src_path = os.path.join(stub_dir, "leaf.v")
        with open(src_path, "w", encoding="utf-8") as handle:
            handle.write("stub source\n")
        with open(vo_path, "wb") as handle:
            handle.write(VO_MAGIC + b"payload")
        os.utime(src_path, (1, 1))
        # forward slashes keep the generated stub sources escape-free on
        # Windows paths (a backslash path inside a generated string
        # literal is a SyntaxError via \U escapes)
        vo_fwd = vo_path.replace(os.sep, "/")
        src_fwd = src_path.replace(os.sep, "/")
        script_green = (
            "import sys\n"
            "sys.stdout.write('vo=%s\\nsrc=%s\\nstep ok\\n"
            "%s\\n')\n" % (vo_fwd, src_fwd, PA_MARKER))
        stub_green = os.path.join(stub_dir, "coqc.py")
        with open(stub_green, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(script_green)
        gate_compile = {"name": "stub-compile",
                        "cmd": [sys.executable or "python", "-I",
                                stub_green],
                        "expect_rc": 0, "capture_stderr": True}
        compile_plan = {
            "wave": {"id": "e4-demo", "version": "1", "budget": 1,
                     "carrier": "dry_run"}, "shared": None,
            "phases": [{"name": "build", "join": "seq", "seats": [],
                        "gates": [gate_compile]}],
            "plugins": {"before_intake": [], "after_route": [],
                        "ask_transform": [], "receipt_adjudicator": [],
                        "feedback_sink": []},
            "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                    "domain": "e4"}, "holes": []}
        spool4 = os.path.join(work, "spool4")
        os.makedirs(spool4, exist_ok=True)
        loop4 = run_loop(compile_plan, spool4,
                         Journal(os.path.join(work, "e4-journal.jsonl")))
        marker_plan = {
            "wave": {"id": "e4b-demo", "version": "1", "budget": 1,
                     "carrier": "dry_run"}, "shared": None,
            "phases": [{"name": "build", "join": "seq", "seats": [],
                        "gates": [dict(gate_compile)]}],
            "plugins": dict(compile_plan["plugins"]),
            "prm": dict(compile_plan["prm"]), "holes": []}
        # strip the PA marker from the stub: a second compile-face stub
        # (own directory, same face name so classification still fires)
        stub2_dir = os.path.join(work, "stub2")
        os.makedirs(stub2_dir, exist_ok=True)
        stub_nopa = os.path.join(stub2_dir, "coqc.py")
        with open(stub_nopa, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("import sys\n"
                     "sys.stdout.write('vo=%s\\nsrc=%s\\nstep ok\\n')\n"
                     % (vo_fwd, src_fwd))
        marker_plan["phases"][0]["gates"][0]["cmd"] = [
            sys.executable or "python", "-I", stub_nopa]
        spool5 = os.path.join(work, "spool5")
        os.makedirs(spool5, exist_ok=True)
        loop5 = run_loop(marker_plan, spool5,
                         Journal(os.path.join(work, "e4b-journal.jsonl")))
        ev = (loop4["targets"][0]["history"][-1]["evidence"]
              if loop4["targets"][0]["history"] else {})
        ok &= _report(
            "o05", "evidence-four: all four members green in one round; "
            "PA missing = never green", (
                loop4["green"] and loop4["rounds"] == 1
                and all(ev.get(k) is True for k in
                        ("RC", "PA", "MAGIC", "MTIME"))
                and not loop5["green"]
                and loop5["rounds"] == ROUND_CAP),
            "green in round 1 + PA-less variant capped red",
            ["loop4 green=%s rounds=%d evidence=%s"
             % (loop4["green"], loop4["rounds"], json.dumps(ev)),
             "loop5 green=%s rounds=%d" % (loop5["green"], loop5["rounds"]),
             "reds=%s" % [r.line() for r in loop5["reds"]][:2]])

        # o06 dry-run close: a clean dry run is verdict PLAN with exit
        # RC_GREEN and the receipt first line prints the SAME verdict
        # value (fullrepair-20261213: the old code exited rc=1 RED on
        # the synthetic loop while the receipt printed VERDICT=PLAN);
        # --step-id prefixes every journal row (E1 convention).
        spool6 = os.path.join(work, "spool6")
        journal6 = os.path.join(work, "journal6")
        receipts6 = os.path.join(work, "receipts6")
        plans6 = os.path.join(work, "plans6")
        for directory in (spool6, journal6, receipts6, plans6):
            os.makedirs(directory, exist_ok=True)
        code6, receipt_path6, reds6, summary6 = run(
            card_cov_path, index_path=dirs["index"],
            plans_dir=plans6, spool_dir=spool6,
            journal_dir=journal6, receipts_dir=receipts6,
            derivations_dir=dirs["derivations"],
            sediment_path=dirs["sediment"], gaps_path=dirs["gaps"],
            dry_run=True, step_id_prefix="dry-demo")
        with open(receipt_path6, "r", encoding="utf-8") as handle:
            head6 = handle.read().splitlines()[:4]
        jpath6 = os.path.join(journal6, "orch-cov-demo.orchestrator.jsonl")
        jprefix6 = True
        with open(jpath6, "r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip() and not json.loads(line)["step_id"] \
                        .startswith("dry-demo."):
                    jprefix6 = False
        ok &= _report(
            "o06", "dry-run clean close: PLAN verdict, exit 0, receipt "
            "first line same source, step-id prefix on every journal row", (
                code6 == RC_GREEN and summary6["verdict"] == "PLAN"
                and any(line == "VERDICT=PLAN" for line in head6)
                and not reds6 and jprefix6
                and summary6["spawn"]["wrapper"] is None),
            "rc=0 + PLAN + VERDICT=PLAN first line + prefixed rows",
            ["code=%d verdict=%s" % (code6, summary6["verdict"]),
             "receipt_head=%s" % head6,
             "reds=%s" % [r.line() for r in reds6]])

        # o07 verdict single source: an adjudicated not-admitted close
        # blocks GREEN (fullrepair-20261213: the old criterion checked
        # the PRM status alone); pending admits; the loop and the
        # seeded-negative reds still block; a dry run is PLAN when
        # clean and RED when it produced red lines.
        ok &= _report(
            "o07", "derive_verdict vectors: not-admitted blocks GREEN, "
            "pending admits, dry clean PLAN / dry red RED", (
                derive_verdict(True, [], {"status": "adjudicated",
                                          "verdict": "not-admitted"})
                == "RED"
                and derive_verdict(True, [], {"status": "adjudicated",
                                              "verdict": "admitted"})
                == "GREEN"
                and derive_verdict(True, [], {"status": "adjudicated",
                                              "verdict": "pending"})
                == "GREEN"
                and derive_verdict(True, [], {"status": "skipped-honest"})
                == "GREEN"
                and derive_verdict(False, [], {"status": "adjudicated",
                                               "verdict": "admitted"})
                == "RED"
                and derive_verdict(True, [Red("OR-E-NEGATIVE-MATCH", "n",
                                              "x")],
                                   {"status": "adjudicated",
                                    "verdict": "admitted"}) == "RED"
                and derive_verdict(False, [], {}, reds=[],
                                   dry_run=True) == "PLAN"
                and derive_verdict(False, [], {},
                                   reds=[Red("OR-C7-X", "f", "h")],
                                   dry_run=True) == "RED"),
            "8 vectors green/blocked exactly as derived",
            ["not-admitted->%s" % derive_verdict(
                True, [], {"status": "adjudicated",
                           "verdict": "not-admitted"}),
             "dry-red->%s" % derive_verdict(False, [], {},
                                            reds=[Red("X", "f", "h")],
                                            dry_run=True)])

        # o08 ingest: the `_` namespace and the legacy literal context
        # name are exempt (the read_spool family, zcode_bridge.py:445);
        # genuine junk stays a red and is counted once across sweeps; a
        # late-landing packet joins through merge_ingest (idempotent by
        # content sha256).
        spool8 = os.path.join(work, "spool8")
        os.makedirs(spool8, exist_ok=True)
        with open(os.path.join(spool8, "a.receipt.json"), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"seat": "a", "state": "PASS",
                                     "evidence": "first"}))
        for junk in ("_zcode-bridge-context.json",
                     "zcode-bridge-context.json"):
            with open(os.path.join(spool8, junk), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps({"wave_id": "x", "seats": []}))
        with open(os.path.join(spool8, "junk.json"), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"nope": True}))
        recs8, reds8 = ingest_receipts(spool8)
        with open(os.path.join(spool8, "b.receipt.json"), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"seat": "b", "state": "PASS",
                                     "evidence": "late landing"}))
        recs8, reds8 = merge_ingest(spool8, recs8, reds8)
        recs8, reds8 = merge_ingest(spool8, recs8, reds8)
        ok &= _report(
            "o08", "ingest exemptions + late merge: _/legacy exempt, "
            "junk red once, late packet joins, re-sweep idempotent", (
                len(recs8) == 2
                and [r["file"] for r in recs8] == ["a.receipt.json",
                                                   "b.receipt.json"]
                and len(reds8) == 1
                and reds8[0].code == "OR-C7-RECEIPT-SHAPE"
                and reds8[0].field == "spool.junk.json"),
            "2 records + exactly one junk.json shape red",
            ["records=%s" % [r["file"] for r in recs8],
             "reds=%s" % [r.line() for r in reds8]])

        # o09 second entry: the first live run renders the wrapper
        # through the real bridge face; the second run on the same
        # spool settles the spawn stage on the preexisting wrapper
        # (sha-accounted) and stays green -- fullrepair-20261213: the
        # old code re-invoked the render, which can only die on
        # OR-E-SPAWN-RED (the bridge's PH-C9-WRAPPER-CONFLICT, it never
        # overwrites), breaking every second entry into a wave.
        spool9 = os.path.join(work, "spool9")
        journal9 = os.path.join(work, "journal9")
        receipts9 = os.path.join(work, "receipts9")
        for directory in (spool9, journal9, receipts9):
            os.makedirs(directory, exist_ok=True)
        code9a, _rp9a, reds9a, sum9a = run(
            card_cov_path, index_path=dirs["index"],
            plans_dir=os.path.join(work, "plans9"),
            spool_dir=spool9, journal_dir=journal9,
            receipts_dir=receipts9, derivations_dir=dirs["derivations"],
            sediment_path=dirs["sediment"], gaps_path=dirs["gaps"])
        code9b, _rp9b, reds9b, sum9b = run(
            card_cov_path, index_path=dirs["index"],
            plans_dir=os.path.join(work, "plans9"),
            spool_dir=spool9, journal_dir=journal9,
            receipts_dir=receipts9, derivations_dir=dirs["derivations"],
            sediment_path=dirs["sediment"], gaps_path=dirs["gaps"])
        sum9a_spawn = sum9a["spawn"]["summary"] or {}
        sum9b_spawn = sum9b["spawn"]["summary"] or {}
        ok &= _report(
            "o09", "second entry: preexisting wrapper settles by sha, "
            "render face not re-invoked, run stays green", (
                code9a == RC_GREEN and code9b == RC_GREEN
                and sum9a_spawn.get("wrapper_settled") is not True
                and sum9b_spawn.get("wrapper_settled") is True
                and not any("OR-E-SPAWN-RED" in r.line()
                            for r in reds9b)),
            "run1 rendered + run2 settled, both green, no SPAWN-RED",
            ["code_a=%d code_b=%d" % (code9a, code9b),
             "spawn_b=%s" % json.dumps({k: sum9b_spawn.get(k)
                                        for k in ("wrapper_settled",
                                                  "wrapper_sha256")}),
             "reds_b=%s" % [r.line() for r in reds9b][:3]])
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("rwf_orchestrator selftest:", "PASS" if ok else "RED")
    return RC_GREEN if ok else RC_RED


if __name__ == "__main__":
    sys.exit(main())
