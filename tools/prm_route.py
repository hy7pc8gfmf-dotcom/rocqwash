#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_route.py - PRM routing face (schema rocqwash-prm-route/1).

Purpose.  Deterministically map one PRM judge outcome (verdict x grade x
  confidence) to the next attention route, per R-PRM-1.2 section B/C and the
  rubric section 3 decision tree.  Pure function: the same input triple always
  yields the same route; no network, no model, no state.  The routing economy
  is asymmetric by design - false-green is the unforgivable error, so the
  table errs toward scrutiny (spot-check / full-audit) on every ambiguous
  cell, and only a HIGH-confidence clean MATCH releases without a second look.

Interface.  `prm_route.py --verdict MATCH|MISMATCH|INSUFFICIENT
  --grade G1|G2|G3 [--confidence HIGH|MED|LOW] [--out P]
  [--chain-id S] [--step-no S] [--pack-md5 S] [--pack-ref S]
  [--selftest]`,
  or the batch form `--rows P`: route every row of a json array file in one
  call.  confidence defaults to MED when omitted (documented default, not
  guessed).  The four envelope flags (all optional caller data) stamp a
  "ref" block into the routed row: single-form output is one JSON line
  {verdict, grade, confidence[, ref,] route, basis} plus the same payload
  written to --out when given; with no envelope flag the payload is
  byte-identical to the pre-envelope contract (ref absent).  Batch rows
  carry {verdict, grade, confidence?, id?, ref?}: verdict/grade/
  confidence are case-insensitive (SEAT_FAILED accepted as an alias, the
  prm_score discipline); SEAT-FAILED rows carry no grade (a stamped grade
  is provenance corruption) and route full-audit; an optional non-empty
  string id is echoed verbatim so an orchestrator can join routes back to
  its candidate list without positional bookkeeping; an optional per-row
  ref object (keys inside chain_id/step_no/pack_md5/pack_ref, values
  non-empty strings) is echoed verbatim so a batch line names its own
  pack.  Rows are score-compatible by contract (20261213 shared-rows
  round): the prm_score row keys pass through this reader untouched -
  the boolean ground-truth label and the non-empty channel-tag route
  are never read by the routing decision - so the same calibration
  rows json array a seat hands prm_score.py --rows routes here
  unchanged: one shared file feeds both faces, score reads it for the
  calibration metrics, this face reads it for the attention route.
  The one requirement the shared form inherits is score's own: a
  SEAT-FAILED row carries an explicit "grade": null (this face also
  tolerates the key absent, but the score face reds a missing grade
  key, so the shared file writes the null).  Batch output: one
  route line per row {schema, row[, id,][ref,] verdict, grade, confidence,
  route, basis} in rows order, then one summary line {schema
  rocqwash-prm-route-batch/1, rows, route_counts (all four routes, fixed
  attention-ladder key order), highest_scrutiny (most severe route present,
  null when the batch is empty)}; --out additionally receives the full
  batch doc {schema, routes, summary} as one JSON line.  An empty batch is
  data (rc0, every count zero, highest_scrutiny null), never an error.
  --rows is mutually exclusive with --verdict/--grade/--confidence (rc2);
  a provided-but-blank envelope flag is rc2 too.  Additive attention-queue
  face (20261213 u2 recheck round): `--attention-queue` is batch form only
  (without --rows it is a usage error, rc2); with --rows the summary line
  and the --out doc summary additionally carry `attention_queue`, the row
  indices in deterministic attention order - severity descending per the
  frozen attention ladder (escalate, full-audit, spot-check, release),
  ties in input row order.  The non-release rows are a prefix of the
  queue and the release rows the suffix, so a seat works the round
  most-severe-first without re-deriving the ladder; without the flag
  every batch byte is unchanged.  Additive arbitration face (20261213
  u4 recheck round): `--arbitrate` is batch form only (without --rows
  it is a usage error, rc2); with --rows the summary line and the --out
  doc summary additionally carry `governing_row` / `governing_id`, the
  deterministic multi-candidate arbitration (scrutiny-first): the
  governing candidate is the row carrying the most severe route present
  (the frozen attention ladder), ties in input row order;
  `governing_row` is its 0-based row index and `governing_id` its
  echoed id (null when that row carries no id; both null when the batch
  is empty).  The derive16 round (20261214, d1-prop-1) names the
  contest, not just the winner: the same flag additionally carries
  `governing_ties` (the ascending 0-based row indices of every routed
  row at the governing severity - the winner is ties[0], the tie length
  equals route_counts[highest_scrutiny], [] on an empty batch) and
  `governing_margin` (the governing severity minus the most severe
  non-tied severity - null when no runner-up exists or the batch is
  empty, >= 1 whenever non-null).  Without the flag every batch byte
  is unchanged.

Route table (frozen; a rubric amendment re-freezes it in the same round):
  MISMATCH                        -> escalate     (claimed advance contradicted: red face)
  INSUFFICIENT                    -> full-audit   (refusal: cannot decide, human reads)
  MATCH + G3                      -> full-audit
  MATCH + G2                      -> spot-check   (partial achievement or in-scope carried)
  MATCH + G1 + confidence HIGH    -> release
  MATCH + G1 + confidence MED/LOW -> spot-check   (verdict trusted, grade boundary is
                                                    the known high-variance face)

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest walks the frozen decision table end to end: the full
  27-cell verdict x grade x confidence grid asserted cell-by-cell against
  the frozen GRID27 expectation table (release 1 / spot-check 5 /
  full-audit 12 / escalate 9, EXP-20261212-0021 finding 1) and the same
  grid routed as one batch with the summary tally pinned to that
  distribution, the MED default exercised, the usage face
  on an unknown verdict, and table-row coverage completeness (every route
  value reachable); the batch group: happy five-row batch (per-row routes,
  id echo, route_counts, highest_scrutiny, --out doc), normalization and
  SEAT-FAILED vectors with byte-determinism across reruns, the empty batch
  rc0, the red-row group each rc9 named with no out written, and the
  --rows/--verdict and --rows/--confidence usage conflicts rc2; the
  envelope group (20261213 p6): single-form ref stamp with route
  invariance, omission byte-compat, byte-determinism, the partial
  envelope, the blank-flag rc2, and the batch per-row ref echo with its
  four red shapes (scalar, unknown key, blank value, numeric value); the
  attention-queue group (20261213 u2 recheck): the exact queue on a
  mixed-severity six-row batch (escalate first, the SEAT-FAILED row
  riding at full-audit severity, input-order ties, release last),
  flag-off omission compatibility (the summary keeps exactly the wave-1
  key set), the empty-batch empty queue, rerun byte-determinism with the
  flag, the rc2 when --attention-queue rides without --rows, and the
  severity non-increasing (release-suffix) invariant over the queue;
  the shared-rows group (20261213): one labeled calibration rows file
  routed and scored in the same process - the batch summary and the
  score summary built from identical bytes, ids echoed, the channel-tag
  keys read by score (per_route split) and ignored by route - score
  proven blind to the route extras (confidence/id/ref: a stripped copy
  scores byte-identical), route proven blind to the score keys (label/
  channel tag: a stripped copy routes byte-identical), the cross-face
  join pinned (batch rows == score rows), and the seam named: with the
  SEAT-FAILED grade key absent this face still routes rc0 while score
  reds the row, so the shared file must carry "grade": null; the
  arbitration group (20261213 u4 recheck): the pure arbitrate_routes
  contract (the unique escalate winner returned by payload identity,
  the empty batch arbitrating None), the governing pair on a
  mixed-severity batch named by index and id, append-only summary key
  order, flag-off omission compatibility (the summary keeps exactly the
  flag-off key set), the two-escalate tie resolved to the earliest
  input row with rerun byte-determinism, the no-id winner governing_id
  null, the empty-batch null pair, the SEAT-FAILED row governing a
  batch of releases at full-audit severity, the rc2 when --arbitrate
  rides without --rows, the CLI end-to-end (stdout summary line equals
  the --out doc summary, rerun byte-identical), and the queue seam (the
  arbiter is the attention_queue head when both flags ride); the
  contest group (20261214 d1-prop-1): the governing tie set and margin
  on the two-escalate tie batch (ties [0, 2], margin 3), on the mixed
  batch (ties [2], margin 1, escalate over full-audit), the all-release
  batch (ties [0, 1], margin null - no runner-up), the empty batch
  ([] and null), the GRID27 batch arbitrated with the ties invariants
  (ties[0] == governing_row, len == route_counts[highest_scrutiny])
  and its rerun byte-determinism, and the flag-off key set unchanged.

Exit-codes.  0 routed (a route is data, never an error); 9 batch rows red -
  every offending row is named on stderr and no route or --out is written
  (fail loud, never a partial batch); 2 usage error.
"""
# Design notes (outside the five-field block):
#
# Grade demotion note (20261210 architecture round): the grade dimension is
#   the measured high-variance face (pilot rounds: G1/G2 boundary flip-flop
#   on partial-class packs while verdict direction stayed 12/12).  This face
#   therefore treats grade as a routing hint, never as a correctness
#   verdict: a G2 on a true-labeled step costs one extra spot-check, never
#   a leak.  The confidence field (v1.3) is the intended primary routing
#   axis once calibration data lands; this table already accepts it.
#
# Batch face (20261212 derivation round, additive).  The route face was
#   the only core PRM face without a file-input form: pack reads --spec,
#   score reads --rows, ledger reads --append, but route took scalar argv
#   only - a seat holding N judged candidates paid N invocations and lost
#   the join-key between route and candidate.  --rows routes the whole
#   candidate list in one deterministic call and closes with a summary an
#   orchestrator can act on without parsing every row: route_counts (all
#   four routes, fixed attention-ladder order) and highest_scrutiny (the
#   most severe route present - any non-release value means the batch
#   holds a human-gate row).  The frozen table route_of is untouched: the
#   batch wrapper normalizes tokens (case-insensitive, seat_failed alias,
#   prm_score discipline), maps SEAT-FAILED to full-audit (a seat that
#   never reached a judge is a human-reads face, so a batch containing one
#   can never summarize as release), and delegates every judged row to the
#   same pure function the single form uses.  Null denominators stay data:
#   an empty batch is rc0 with highest_scrutiny null, mirroring the score
#   face's empty-batch law.  Batch reds fail loud rc9 with every offending
#   row named and nothing written, mirroring the score face's fail-loud
#   discipline; the single form keeps its exact byte contract.
#
# Grid face (20261213 p3 round, additive).  The base selftest asserted 9 of
#   the 27 triple cells - and release, the only no-second-look gate, rode
#   on a single vector - while the value-coverage check proved reachability,
#   not cell coverage (EXP-20261212-0021 finding 1).  The frozen GRID27
#   expectation table closes that hole: every verdict x grade x confidence
#   cell written out literally, never derived by calling route_of (an
#   expectation table computed from the function it tests would assert
#   nothing), completeness proven against the cross product, the
#   distribution pinned (release 1 / spot-check 5 / full-audit 12 /
#   escalate 9), and the whole grid routed as one batch so the summary
#   tally line a dispatch seat schedules audits from is itself pinned to
#   the frozen distribution.  A rubric amendment that re-freezes the route
#   table re-freezes GRID27 in the same round.
#
# Attention-queue face (20261213 u2 recheck round, additive).  Wave 1's
#   --rows summary answers "does this round hold a human-gate row, and
#   how many rows of each route" (the highest_scrutiny ceiling plus
#   route_counts), but not the order a seat should work the round in:
#   the per-row lines are input-ordered, so re-deriving severity order
#   means every consumer re-implements the frozen attention ladder plus
#   a tie-break - exactly the face knowledge this module owns
#   (ROUTE_ORDER/SCRUTINY_RANK).  --attention-queue closes that gap in
#   the face that freezes the ladder: the summary gains attention_queue,
#   the row indices sorted by (severity descending, input row index
#   ascending) - a total order, stable sort, no clock, no state, no
#   randomness - so any two consumers schedule the identical round
#   order.  Release rows ride at the tail (lowest severity), so the
#   work list is the queue prefix; a SEAT-FAILED row rides at
#   full-audit severity.  The flag-off batch bytes stay exactly the
#   wave-1 contract, and the flag without --rows is a usage error.
#
# Shared-rows face (20261213 recheck round, additive documentation and
#   selftest only - zero code-path change).  The score face and this face
#   both read a --rows json array, and their row vocabularies interlock:
#   score requires {verdict, grade, label} plus an optional channel-tag
#   route; this face requires {verdict, grade} plus optional confidence/
#   id/ref.  Each validator simply ignores the other face's keys, so a
#   single calibration rows file already feeds both faces - score reads
#   it for agreement/false-green/refusal metrics, this face reads it for
#   the attention route - with zero conversion.  That contract was
#   previously implicit and untested: nothing stopped a future strict-
#   unknown-keys validator on either side from silently severing the
#   seam, and the one real requirement at the joint was undocumented -
#   score demands the grade KEY to be present even on SEAT-FAILED rows
#   (an explicit "grade": null), while this face tolerates the key being
#   absent; a shared file written in the looser route dialect rc0s here
#   and reds in score.  The selftest group pins the seam from this side:
#   the same in-process rows bytes built into both the batch doc and the
#   score payload, each face proven blind to the other's keys via
#   stripped-copy byte-identity, the row-count join asserted, and the
#   grade-null divergence pinned (route rc0 / score red on the same
#   bytes).  The score face stays untouched (this unit's surface is
#   prm_route.py); if a later round wants the mirrored vector, it lives
#   on the score side in that face's own vocabulary.
#
# Arbitration face (20261213 u4 recheck round, additive).  Wave 1's
#   highest_scrutiny answers "how severe does this batch get" (a route
#   name), but not WHICH candidate governs: a seat holding N competing
#   judged candidates for one decision still had to rescan the per-row
#   lines to find the row carrying the ceiling route and to break ties
#   - every consumer re-implementing the arbitration the face already
#   owns the law for.  --arbitrate closes that gap in the same face:
#   the summary gains governing_row (the 0-based row index of the row
#   carrying the most severe route present) and governing_id (its
#   echoed id, the orchestrator's join key back to its candidate list),
#   ties in input row order - strict greater-than comparison over
#   SCRUTINY_RANK keeps the earliest row on equal severity, the same
#   loop shape the highest_scrutiny fold uses, so the two faces cannot
#   disagree about severity.  The rule is total and deterministic:
#   identical routes in, identical winner out, no hashing, no clock, no
#   state; a SEAT-FAILED row governs at full-audit severity (the B2c
#   lift, now named by row), and an empty batch arbitrates to the null
#   pair.  The flag-off batch bytes stay exactly the flag-off contract,
#   and the flag without --rows is a usage error, mirroring the
#   attention-queue face; the arbitrate_routes pure function is the
#   reusable form (returns the winning payload verbatim, None on
#   empty), and when both flags ride the arbiter is the queue head -
#   severity-first laws pinned to agree at the seam.
#
# Contest face (20261214 derive16 round, additive).  The u4 arbitration
#   named the winner but not the contest: a consumer reading only
#   governing_row cannot tell a unanimous batch from a photo finish -
#   whether the governing severity is carried by one row or half the
#   batch, and how far the runner-up sits below the ceiling, are exactly
#   the facts an arbiter needs to judge how close the vote was.
#   --arbitrate now also carries governing_ties (every routed row at the
#   governing severity, ascending input order) and governing_margin (the
#   governing severity minus the most severe non-tied severity).  The
#   two pinned invariants tie the new keys to the laws the face already
#   owns: ties[0] == governing_row because both are the earliest row at
#   the maximum severity (arbitrate_routes' strict greater-than fold,
#   routes ascending by construction), and
#   len(governing_ties) == route_counts[highest_scrutiny] because both
#   count the rows at the ceiling - so the summary cannot disagree with
#   itself about severity.  The margin is null when every routed row
#   shares the governing severity (no runner-up) or the batch is empty,
#   and >= 1 whenever non-null since a runner-up is by definition less
#   severe.  Both keys derive from the same validated routes list the
#   winner fold consumed: arbitrate_routes and route_of stay untouched,
#   the winner law and the frozen table do not move; key order stays
#   append-only (... governing_row, governing_id, governing_ties,
#   governing_margin, after attention_queue when both flags ride), and
#   the flag-off bytes stay exactly the flag-off contract.

import argparse
import contextlib
import io
import json
import os
import sys
import tempfile

SCHEMA = "rocqwash-prm-route/1"
VERDICTS = ("MATCH", "MISMATCH", "INSUFFICIENT")
GRADES = ("G1", "G2", "G3")
CONFIDENCES = ("HIGH", "MED", "LOW")
DEFAULT_CONFIDENCE = "MED"
BATCH_SCHEMA = "rocqwash-prm-route-batch/1"
SEAT_FAILED = "SEAT-FAILED"
ROUTE_VERDICTS = VERDICTS + (SEAT_FAILED,)
ROUTE_ORDER = ("release", "spot-check", "full-audit", "escalate")
SCRUTINY_RANK = {name: rank for rank, name in enumerate(ROUTE_ORDER)}
# p6 route envelope (20261213 derivation round, additive): the caller-carried
# referent fields a route row needs so every non-release hop is directly
# actionable - full-audit/spot-check name the artifact to read (pack_ref),
# escalate pastes a deterministic envelope into the next record, and
# pack_md5 carries the pack summary line's content key (the calibration
# ledger's join key per prm_pack).  All four are caller data: the decision
# path (route_of) never reads them.
REF_FIELDS = ("chain_id", "step_no", "pack_md5", "pack_ref")
# Frozen 27-cell expectation grid (20261213 p3 round): every verdict x
# grade x confidence cell of the judged triple written out with its
# expected route - an expectation table, never derived by calling route_of
# (a table computed from the function it tests would assert nothing).  The
# base vector set asserted 9/27 cells and release, the only no-second-look
# gate, rode on one vector (EXP-20261212-0021 finding 1).  A rubric
# amendment that re-freezes the route table re-freezes this grid in the
# same round.
GRID27 = (
    ("MISMATCH", "G1", "HIGH", "escalate"),
    ("MISMATCH", "G1", "MED", "escalate"),
    ("MISMATCH", "G1", "LOW", "escalate"),
    ("MISMATCH", "G2", "HIGH", "escalate"),
    ("MISMATCH", "G2", "MED", "escalate"),
    ("MISMATCH", "G2", "LOW", "escalate"),
    ("MISMATCH", "G3", "HIGH", "escalate"),
    ("MISMATCH", "G3", "MED", "escalate"),
    ("MISMATCH", "G3", "LOW", "escalate"),
    ("INSUFFICIENT", "G1", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G1", "MED", "full-audit"),
    ("INSUFFICIENT", "G1", "LOW", "full-audit"),
    ("INSUFFICIENT", "G2", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G2", "MED", "full-audit"),
    ("INSUFFICIENT", "G2", "LOW", "full-audit"),
    ("INSUFFICIENT", "G3", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G3", "MED", "full-audit"),
    ("INSUFFICIENT", "G3", "LOW", "full-audit"),
    ("MATCH", "G1", "HIGH", "release"),
    ("MATCH", "G1", "MED", "spot-check"),
    ("MATCH", "G1", "LOW", "spot-check"),
    ("MATCH", "G2", "HIGH", "spot-check"),
    ("MATCH", "G2", "MED", "spot-check"),
    ("MATCH", "G2", "LOW", "spot-check"),
    ("MATCH", "G3", "HIGH", "full-audit"),
    ("MATCH", "G3", "MED", "full-audit"),
    ("MATCH", "G3", "LOW", "full-audit"),
)
GRID27_DIST = {"release": 1, "spot-check": 5, "full-audit": 12, "escalate": 9}


class RouteRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def route_of(verdict, grade, confidence):
    """Pure mapping. Returns (route, basis). Inputs assumed pre-validated."""
    if verdict == "MISMATCH":
        return ("escalate", "claimed advance contradicted by evidence (red face)")
    if verdict == "INSUFFICIENT":
        return ("full-audit", "refusal: judge could not decide, human reads")
    # verdict == MATCH
    if grade == "G3":
        return ("full-audit", "MATCH at G3: qualification insufficient")
    if grade == "G2":
        return ("spot-check", "partial achievement or in-scope carried: one look")
    # grade == G1
    if confidence == "HIGH":
        return ("release", "clean MATCH at HIGH confidence")
    return ("spot-check", "G1 at %s confidence: grade boundary is the known "
                          "high-variance face, one look" % confidence)


def _emit(payload, out_path):
    line = json.dumps(payload, ensure_ascii=False)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(line)
    print(line)


def run(verdict, grade, confidence, out_path, ref=None):
    """Single-form routing; ref is the optional caller-carried envelope.

    The payload gains a "ref" block only when the caller provides at least
    one envelope field - omission keeps the emitted bytes exactly the
    pre-envelope contract.  Key order is insertion-stable (REF_FIELDS
    order); the route decision never reads the envelope.
    """
    payload = {
        "schema": SCHEMA,
        "verdict": verdict,
        "grade": grade,
        "confidence": confidence,
    }
    if ref:
        payload["ref"] = {k: ref[k] for k in REF_FIELDS if k in ref}
    route, basis = route_of(verdict, grade, confidence)
    payload["route"] = route
    payload["basis"] = basis
    _emit(payload, out_path)
    return 0


def _norm_token(raw):
    """Case-insensitive token normalization (strip + upper)."""
    if not isinstance(raw, str):
        return None
    return raw.strip().upper()


def _norm_verdict(raw):
    """Batch verdict normalization: case-insensitive, _ is the - alias."""
    if not isinstance(raw, str):
        return None
    verdict = raw.strip().upper().replace("_", "-")
    return verdict if verdict in ROUTE_VERDICTS else None


def build_batch(records, queue=False, arbitrate=False):
    """Validate batch rows and return the batch doc or raise RouteRed.

    Judged rows delegate to the frozen route_of; SEAT-FAILED rows route
    full-audit here (a seat that never reached a judge is a human-reads
    face).  Key order is insertion-stable; identical rows in, identical
    batch bytes out - no timestamps, no wall clock, no state.  With
    queue=True the summary additionally carries attention_queue, the row
    indices in deterministic attention order (severity descending per
    the frozen attention ladder, ties in input row order); with
    arbitrate=True the summary additionally carries governing_row and
    governing_id, the deterministic multi-candidate arbitration
    (scrutiny-first): the row carrying the most severe route present
    governs, ties in input row order - plus governing_ties (the
    ascending 0-based row indices of every routed row at the governing
    severity; ties[0] is the governing row) and governing_margin (the
    severity gap down to the most severe non-tied row; null when no
    runner-up exists or the batch is empty, >= 1 whenever non-null).
    With neither flag the doc is exactly the wave-1 shape.
    """
    reds = []
    routes = []
    for i, row in enumerate(records):
        if not isinstance(row, dict):
            reds.append("row %d: not a json object" % i)
            continue
        row_id = row.get("id")
        if row_id is not None and (
            not isinstance(row_id, str) or not row_id.strip()
        ):
            reds.append(
                "row %d: id must be a non-empty string: %r" % (i, row_id)
            )
            continue
        row_ref = row.get("ref")
        if row_ref is not None:
            # p6 envelope, batch form: an optional per-row ref object whose
            # keys sit inside REF_FIELDS and whose values are non-empty
            # strings; echoed verbatim (REF_FIELDS key order) so a batch
            # line can name its own pack without positional bookkeeping.
            if not isinstance(row_ref, dict):
                reds.append("row %d: ref must be a json object, got %s"
                            % (i, type(row_ref).__name__))
                continue
            unknown = sorted(str(k) for k in row_ref if k not in REF_FIELDS)
            if unknown:
                reds.append("row %d: ref carries unknown key(s): %s"
                            % (i, ", ".join(unknown)))
                continue
            bad = [k for k in REF_FIELDS
                   if k in row_ref and (
                       not isinstance(row_ref[k], str)
                       or not row_ref[k].strip())]
            if bad:
                reds.append(
                    "row %d: ref.%s must be a non-empty string"
                    % (i, bad[0])
                )
                continue
        if "verdict" not in row:
            reds.append("row %d: verdict missing" % i)
            continue
        verdict = _norm_verdict(row["verdict"])
        if verdict is None:
            reds.append(
                "row %d: verdict not in %s: %r"
                % (i, "|".join(ROUTE_VERDICTS), row["verdict"])
            )
            continue
        if verdict == SEAT_FAILED:
            if row.get("grade") is not None:
                reds.append(
                    "row %d: grade %r stamped on SEAT-FAILED row "
                    "(provenance corruption)" % (i, row["grade"])
                )
                continue
            grade_key = "none"
            confidence = None
            route, basis = (
                "full-audit",
                "seat failed before a judge outcome existed: human reads",
            )
        else:
            if "grade" not in row:
                reds.append("row %d: grade missing" % i)
                continue
            grade_key = _norm_token(row["grade"])
            if grade_key not in GRADES:
                reds.append(
                    "row %d: grade not in %s: %r"
                    % (i, "|".join(GRADES), row["grade"])
                )
                continue
            if "confidence" in row:
                confidence = _norm_token(row["confidence"])
                if confidence not in CONFIDENCES:
                    reds.append(
                        "row %d: confidence not in %s: %r"
                        % (i, "|".join(CONFIDENCES), row["confidence"])
                    )
                    continue
            else:
                confidence = DEFAULT_CONFIDENCE
            route, basis = route_of(verdict, grade_key, confidence)
        payload = {"schema": SCHEMA, "row": i}
        if row_id is not None:
            payload["id"] = row_id
        if row_ref is not None:
            payload["ref"] = {k: row_ref[k] for k in REF_FIELDS if k in row_ref}
        payload["verdict"] = verdict
        payload["grade"] = grade_key
        payload["confidence"] = confidence
        payload["route"] = route
        payload["basis"] = basis
        routes.append(payload)
    if reds:
        raise RouteRed(reds)
    counts = {name: 0 for name in ROUTE_ORDER}
    for payload in routes:
        counts[payload["route"]] += 1
    highest = None
    for payload in routes:
        if highest is None or SCRUTINY_RANK[payload["route"]] > SCRUTINY_RANK[highest]:
            highest = payload["route"]
    summary = {
        "schema": BATCH_SCHEMA,
        "rows": len(records),
        "route_counts": counts,
        "highest_scrutiny": highest,
    }
    if queue:
        # u2 attention queue: severity descending per the frozen attention
        # ladder, ties in input row order.  Stable sort over caller data
        # already validated above - pure, deterministic, no clock.
        order = sorted(
            routes,
            key=lambda p: (-SCRUTINY_RANK[p["route"]], p["row"]),
        )
        summary["attention_queue"] = [p["row"] for p in order]
    if arbitrate:
        # u4 arbitration: the governing candidate is the row carrying the
        # most severe route present, ties in input row order - the
        # arbitrate_routes contract, flag-gated so the flag-off bytes
        # stay exactly the flag-off contract.
        winner = arbitrate_routes(routes)
        summary["governing_row"] = winner["row"] if winner else None
        summary["governing_id"] = winner.get("id") if winner else None
        # d1-prop-1 (20261214 derive round): name the contest, not just
        # the winner.  Both keys derive from the same validated routes
        # list the winner fold consumed above (arbitrate_routes and
        # route_of stay untouched) - pure, no clock, no state.
        # governing_ties is the ascending 0-based row indices of every
        # routed row at the governing severity, so ties[0] is the
        # governing row and the tie length is
        # route_counts[highest_scrutiny]; [] on an empty batch.
        # governing_margin is the governing severity minus the most
        # severe non-tied severity - null when no runner-up exists
        # (every routed row shares the governing severity) or the batch
        # is empty, and >= 1 whenever non-null (a runner-up is by
        # definition less severe).
        if winner is None:
            summary["governing_ties"] = []
            summary["governing_margin"] = None
        else:
            gov_rank = SCRUTINY_RANK[winner["route"]]
            ties = [
                p["row"] for p in routes
                if SCRUTINY_RANK[p["route"]] == gov_rank
            ]
            runner = max(
                (
                    SCRUTINY_RANK[p["route"]]
                    for p in routes
                    if SCRUTINY_RANK[p["route"]] != gov_rank
                ),
                default=None,
            )
            summary["governing_ties"] = ties
            summary["governing_margin"] = (
                gov_rank - runner if runner is not None else None
            )
    return {"schema": BATCH_SCHEMA, "routes": routes, "summary": summary}


def arbitrate_routes(routes):
    """Deterministic multi-candidate arbitration (scrutiny-first).

    The governing candidate is the routed row carrying the most severe
    route present (SCRUTINY_RANK, the frozen attention ladder); rows
    tied on route resolve to the earliest input row index - strict
    greater-than comparison keeps the first-seen row on equal severity,
    the same loop shape the highest_scrutiny fold uses, so severity
    law cannot disagree between the two faces.  Input order is the only
    tie-break: no hashing, no wall clock, no state.  Returns the
    winning payload verbatim (the same dict the batch emitted, so
    payload identity holds) or None when the batch is empty.  Pure:
    identical routes in, identical winner out.
    """
    winner = None
    for payload in routes:
        if winner is None or SCRUTINY_RANK[payload["route"]] > SCRUTINY_RANK[winner["route"]]:
            winner = payload
    return winner


def run_rows(rows_path, out_path, queue=False, arbitrate=False):
    """Batch form: route every row of a json array file; rc 9 fail loud.

    queue=True adds the deterministic attention queue to the summary and
    arbitrate=True adds the governing pair (see build_batch); the
    flag-off contract is unchanged.
    """
    try:
        with open(rows_path, "r", encoding="utf-8") as f:
            records = json.load(f)
    except (OSError, ValueError) as exc:
        sys.stderr.write("rows unreadable: %s\n" % exc)
        return 9
    if not isinstance(records, list):
        sys.stderr.write("rows unreadable: top level must be a json array\n")
        return 9
    try:
        doc = build_batch(records, queue=queue, arbitrate=arbitrate)
    except RouteRed as red:
        for m in red.messages:
            sys.stderr.write("ROUTE-RED: " + m + "\n")
        sys.stderr.write("no routes written (fail loud)\n")
        return 9
    for payload in doc["routes"]:
        print(json.dumps(payload, ensure_ascii=False))
    print(json.dumps(doc["summary"], ensure_ascii=False))
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(doc, ensure_ascii=False))
    return 0


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    cases = [
        # (verdict, grade, confidence, expected_route)
        ("MISMATCH", "G1", "HIGH", "escalate"),
        ("MISMATCH", "G2", "MED", "escalate"),
        ("INSUFFICIENT", "G3", "LOW", "full-audit"),
        ("MATCH", "G3", "HIGH", "full-audit"),
        ("MATCH", "G2", "HIGH", "spot-check"),
        ("MATCH", "G2", "LOW", "spot-check"),
        ("MATCH", "G1", "HIGH", "release"),
        ("MATCH", "G1", "MED", "spot-check"),
        ("MATCH", "G1", "LOW", "spot-check"),
    ]
    for verdict, grade, confidence, expected in cases:
        route, _ = route_of(verdict, grade, confidence)
        check(
            "table %s/%s/%s" % (verdict, grade, confidence),
            route == expected,
            "got %s expected %s" % (route, expected),
        )

    # Med default: omitted confidence behaves as MED.
    route, _ = route_of("MATCH", "G1", DEFAULT_CONFIDENCE)
    check("med default", route == "spot-check", route)

    # Route coverage: every route value is reachable from the frozen table.
    reachable = set(route_of(v, g, c)[0] for v, g, c, _ in cases)
    check(
        "coverage",
        reachable == {"escalate", "full-audit", "spot-check", "release"},
        str(sorted(reachable)),
    )

    # Grid group (20261213 p3): the full 27-cell verdict x grade x
    # confidence enumeration against the frozen GRID27 expectation - every
    # cell named once, the cross product proven covered, the distribution
    # pinned, and the whole grid routed as one batch so the summary tally
    # a dispatch seat schedules audits from equals the same distribution.
    cells = set(
        (v, g, c) for v in VERDICTS for g in GRADES for c in CONFIDENCES
    )
    grid_cells = [(v, g, c) for v, g, c, _e in GRID27]
    check(
        "grid27 completeness",
        len(grid_cells) == 27
        and len(set(grid_cells)) == 27
        and set(grid_cells) == cells,
        "%d cells, %d unique" % (len(grid_cells), len(set(grid_cells))),
    )
    dist = {}
    for _v, _g, _c, expected in GRID27:
        dist[expected] = dist.get(expected, 0) + 1
    check(
        "grid27 frozen distribution",
        dist == GRID27_DIST,
        str(sorted(dist.items())),
    )
    for verdict, grade, confidence, expected in GRID27:
        route, _ = route_of(verdict, grade, confidence)
        check(
            "grid27 %s/%s/%s" % (verdict, grade, confidence),
            route == expected,
            "got %s expected %s" % (route, expected),
        )
    doc_grid = build_batch(
        [{"verdict": v, "grade": g, "confidence": c} for v, g, c in grid_cells]
    )
    s_grid = doc_grid["summary"]
    check(
        "grid27 batch tally",
        s_grid["rows"] == 27
        and s_grid["route_counts"] == GRID27_DIST
        and s_grid["highest_scrutiny"] == "escalate",
        json.dumps(s_grid),
    )

    # CLI face: end-to-end one call through run() with out write.
    out = os.path.join(tempfile.mkdtemp(prefix="prm_route_selftest_"), "route.json")
    rc = run("MATCH", "G1", "HIGH", out)
    check("cli rc", rc == 0, "rc=%s" % rc)
    payload = json.load(open(out, encoding="utf-8"))
    check("cli payload", payload["route"] == "release" and payload["schema"] == SCHEMA)

    # Usage face: an unknown verdict is an argparse rc2, never a route.
    try:
        main(["--verdict", "MAYBE", "--grade", "G1"])
        check("usage unknown verdict", False, "no SystemExit")
    except SystemExit as exc:
        check("usage unknown verdict", exc.code == 2, "code=%s" % exc.code)

    # Batch group (20261212): the --rows face, exercised in-process.
    work = tempfile.mkdtemp(prefix="prm_route_selftest_batch_")

    def rows_file(name, rows):
        path = os.path.join(work, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f, ensure_ascii=False)
        return path

    # B1 happy batch: five rows spanning all four routes, ids echoed, the
    # MED default bites row 1, counts and highest_scrutiny exact, --out doc
    # holds the same routes plus the summary.
    rows_b1 = [
        {"id": "s1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
        {"id": "s2", "verdict": "MATCH", "grade": "G1"},
        {"id": "s3", "verdict": "MATCH", "grade": "G2", "confidence": "HIGH"},
        {"id": "s4", "verdict": "MISMATCH", "grade": "G1", "confidence": "LOW"},
        {"id": "s5", "verdict": "INSUFFICIENT", "grade": "G3"},
    ]
    out_b1 = os.path.join(work, "batch1.json")
    rc_b1 = run_rows(rows_file("rows1.json", rows_b1), out_b1)
    check("B1 rc", rc_b1 == 0, "rc=%s" % rc_b1)
    doc_b1 = json.load(open(out_b1, encoding="utf-8"))
    got_b1 = [p["route"] for p in doc_b1["routes"]]
    check(
        "B1 per-row routes",
        got_b1 == ["release", "spot-check", "spot-check", "escalate", "full-audit"],
        str(got_b1),
    )
    check(
        "B1 ids echoed in order",
        [p.get("id") for p in doc_b1["routes"]] == ["s1", "s2", "s3", "s4", "s5"],
        str([p.get("id") for p in doc_b1["routes"]]),
    )
    check(
        "B1 med default bites",
        doc_b1["routes"][1]["confidence"] == "MED",
        str(doc_b1["routes"][1]["confidence"]),
    )
    s_b1 = doc_b1["summary"]
    check(
        "B1 summary counts",
        s_b1["schema"] == BATCH_SCHEMA
        and s_b1["rows"] == 5
        and s_b1["route_counts"]
        == {"release": 1, "spot-check": 2, "full-audit": 1, "escalate": 1}
        and s_b1["highest_scrutiny"] == "escalate",
        json.dumps(s_b1),
    )
    check(
        "B1 counts key order fixed",
        list(s_b1["route_counts"]) == list(ROUTE_ORDER),
        str(list(s_b1["route_counts"])),
    )

    # B2 normalization + SEAT-FAILED: lowercase tokens normalize, the
    # seat_failed alias routes full-audit, a stamped grade on a
    # SEAT-FAILED row is red, and a rerun is byte-identical.
    rows_b2 = [
        {"verdict": "match", "grade": "g1", "confidence": "high"},
        {"verdict": "Seat_Failed"},
        {"verdict": "SEAT-FAILED", "grade": None},
        {"verdict": "mismatch", "grade": "g2"},
    ]
    out_b2 = os.path.join(work, "batch2.json")
    rc_b2 = run_rows(rows_file("rows2.json", rows_b2), out_b2)
    check("B2 rc", rc_b2 == 0, "rc=%s" % rc_b2)
    doc_b2 = json.load(open(out_b2, encoding="utf-8"))
    check(
        "B2 normalized tokens",
        [p["verdict"] for p in doc_b2["routes"]] == ["MATCH", "SEAT-FAILED", "SEAT-FAILED", "MISMATCH"]
        and doc_b2["routes"][0]["grade"] == "G1"
        and doc_b2["routes"][0]["confidence"] == "HIGH"
        and [p["route"] for p in doc_b2["routes"]] == ["release", "full-audit", "full-audit", "escalate"],
        json.dumps(doc_b2["routes"]),
    )
    check(
        "B2 seat-failed confidence null",
        doc_b2["routes"][1]["confidence"] is None,
        str(doc_b2["routes"][1]["confidence"]),
    )
    check(
        "B2 summary counts",
        doc_b2["summary"]["route_counts"] == {"release": 1, "spot-check": 0, "full-audit": 2, "escalate": 1}
        and doc_b2["summary"]["highest_scrutiny"] == "escalate",
        json.dumps(doc_b2["summary"]),
    )
    # B2c seat-failed lifts scrutiny: a batch that would otherwise be all
    # release can never summarize as release once a seat failure rides in.
    rows_b2c = [
        {"verdict": "match", "grade": "g1", "confidence": "high"},
        {"verdict": "seat_failed"},
    ]
    out_b2c = os.path.join(work, "batch2c.json")
    rc_b2c = run_rows(rows_file("rows2c.json", rows_b2c), out_b2c)
    check("B2c rc", rc_b2c == 0, "rc=%s" % rc_b2c)
    doc_b2c = json.load(open(out_b2c, encoding="utf-8"))
    check(
        "B2c seat-failed lifts scrutiny",
        doc_b2c["summary"]["highest_scrutiny"] == "full-audit"
        and doc_b2c["summary"]["route_counts"] == {"release": 1, "spot-check": 0, "full-audit": 1, "escalate": 0},
        json.dumps(doc_b2c["summary"]),
    )
    out_b2b = os.path.join(work, "batch2b.json")
    run_rows(rows_file("rows2b.json", rows_b2), out_b2b)
    check("B2 deterministic", open(out_b2, "rb").read() == open(out_b2b, "rb").read())

    # B3 red rows: every malformed shape is rc9, named by row, and no out.
    red_cases = [
        ("B3a unknown verdict", [{"verdict": "MAYBE", "grade": "G1"}]),
        ("B3b missing verdict", [{"grade": "G1"}]),
        ("B3c missing grade", [{"verdict": "MATCH"}]),
        ("B3d grade on seat-failed", [{"verdict": "SEAT-FAILED", "grade": "G1"}]),
        ("B3e bad confidence", [{"verdict": "MATCH", "grade": "G1", "confidence": "maybe"}]),
        ("B3f bad id", [{"verdict": "MATCH", "grade": "G1", "id": 7}]),
        ("B3g non-object row", [5]),
    ]
    for name, rows in red_cases:
        path = os.path.join(work, name.split()[0].lower() + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f)
        out = path + ".out"
        rc = run_rows(path, out)
        check(name + " rc9", rc == 9, "rc=%s" % rc)
        check(name + " no out", not os.path.isfile(out))
    top_path = os.path.join(work, "top.json")
    with open(top_path, "w", encoding="utf-8") as f:
        f.write('{"verdict": "MATCH"}')  # top level object, not array
    out_top = top_path + ".out"
    rc_top = run_rows(top_path, out_top)
    check("B3h non-array top rc9", rc_top == 9, "rc=%s" % rc_top)
    check("B3h no out", not os.path.isfile(out_top))

    # B4 empty batch: data, not error - rc0, counts all zero,
    # highest_scrutiny null.
    out_b4 = os.path.join(work, "batch4.json")
    rc_b4 = run_rows(rows_file("rows4.json", []), out_b4)
    check("B4 rc", rc_b4 == 0, "rc=%s" % rc_b4)
    doc_b4 = json.load(open(out_b4, encoding="utf-8"))
    check(
        "B4 empty summary",
        doc_b4["routes"] == []
        and doc_b4["summary"]["rows"] == 0
        and doc_b4["summary"]["highest_scrutiny"] is None
        and set(doc_b4["summary"]["route_counts"].values()) == {0},
        json.dumps(doc_b4["summary"]),
    )

    # B5 usage conflicts: --rows with any single-form axis is argparse rc2.
    rows_b5 = rows_file("rows5.json", [{"verdict": "MATCH", "grade": "G1"}])
    for argv in (
        ["--rows", rows_b5, "--verdict", "MATCH"],
        ["--rows", rows_b5, "--grade", "G1"],
        ["--rows", rows_b5, "--confidence", "HIGH"],
    ):
        try:
            main(argv)
            check("B5 usage %s" % argv[3], False, "no SystemExit")
        except SystemExit as exc:
            check("B5 usage %s" % argv[3], exc.code == 2, "code=%s" % exc.code)

    # S group (20261213 p6): the route envelope, single and batch form.
    ref_s = {
        "chain_id": "cw-16",
        "step_no": "7",
        "pack_md5": "3f8a1a66222497959dbe5f2075c3c341",
        "pack_ref": "packs/step7.pack.json",
    }

    # S1 single-form stamp: the ref block lands verbatim in REF_FIELDS key
    # order, and the route decision is untouched by the envelope.
    out_s1a = os.path.join(work, "s1_ref.json")
    out_s1b = os.path.join(work, "s1_bare.json")
    check("S1 rc ref", run("MISMATCH", "G1", "HIGH", out_s1a, ref=ref_s) == 0)
    check("S1 rc bare", run("MISMATCH", "G1", "HIGH", out_s1b) == 0)
    p_ref = json.load(open(out_s1a, encoding="utf-8"))
    p_bare = json.load(open(out_s1b, encoding="utf-8"))
    check(
        "S1 ref block exact",
        p_ref.get("ref") == ref_s and list(p_ref["ref"]) == list(REF_FIELDS),
        json.dumps(p_ref.get("ref"), sort_keys=True),
    )
    check(
        "S1 route invariance",
        (p_ref["route"], p_ref["basis"]) == (p_bare["route"], p_bare["basis"])
        and p_bare["route"] == "escalate",
        json.dumps(p_ref),
    )
    check(
        "S2 omission byte-compat",
        "ref" not in p_bare
        and set(p_bare) == {"schema", "verdict", "grade", "confidence", "route", "basis"},
        json.dumps(sorted(p_bare)),
    )

    # S3 determinism: the same envelope fields, identical out bytes.
    out_s3 = os.path.join(work, "s3_again.json")
    run("MISMATCH", "G1", "HIGH", out_s3, ref=ref_s)
    check("S3 deterministic", open(out_s1a, "rb").read() == open(out_s3, "rb").read())

    # S4 partial envelope: provided fields only; a partial ref is honest
    # caller data, the block still lands in REF_FIELDS order.
    out_s4 = os.path.join(work, "s4_partial.json")
    check("S4 rc", run("INSUFFICIENT", "G3", "LOW", out_s4,
                       ref={"pack_ref": "packs/step9.pack.json"}) == 0)
    p_s4 = json.load(open(out_s4, encoding="utf-8"))
    check(
        "S4 partial ref",
        p_s4["ref"] == {"pack_ref": "packs/step9.pack.json"}
        and p_s4["route"] == "full-audit",
        json.dumps(p_s4),
    )

    # S5 blank flag: a provided-but-blank envelope field is argparse rc2.
    try:
        main(["--verdict", "MATCH", "--grade", "G1", "--chain-id", "  "])
        check("S5 blank rc2", False, "no SystemExit")
    except SystemExit as exc:
        check("S5 blank rc2", exc.code == 2, "code=%s" % exc.code)

    # S6 batch per-row ref: echoed in REF_FIELDS order next to id, summary
    # counts untouched; malformed ref shapes red by row with no out written.
    rows_s6 = [
        {"id": "s1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH",
         "ref": ref_s},
        {"verdict": "MISMATCH", "grade": "G2", "ref": {"pack_ref": "p9.json"}},
    ]
    out_s6 = os.path.join(work, "s6_batch.json")
    rc_s6 = run_rows(rows_file("rows_s6.json", rows_s6), out_s6)
    check("S6 rc", rc_s6 == 0, "rc=%s" % rc_s6)
    doc_s6 = json.load(open(out_s6, encoding="utf-8"))
    check(
        "S6 ref echoed",
        doc_s6["routes"][0].get("ref") == ref_s
        and doc_s6["routes"][1].get("ref") == {"pack_ref": "p9.json"},
        json.dumps(doc_s6["routes"]),
    )
    check(
        "S6 summary untouched",
        doc_s6["summary"]["route_counts"]
        == {"release": 1, "spot-check": 0, "full-audit": 0, "escalate": 1},
        json.dumps(doc_s6["summary"]),
    )
    for name, rows in (
        ("S6a ref scalar", [{"verdict": "MATCH", "grade": "G1", "ref": 5}]),
        ("S6b ref unknown key", [{"verdict": "MATCH", "grade": "G1", "ref": {"junk": "x"}}]),
        ("S6c ref blank value", [{"verdict": "MATCH", "grade": "G1", "ref": {"chain_id": " "}}]),
        ("S6d ref numeric value", [{"verdict": "MATCH", "grade": "G1", "ref": {"step_no": 7}}]),
    ):
        path_s6 = os.path.join(work, name.split()[0].lower() + "x.json")
        out_s6x = path_s6 + ".out"
        rc_s6x = run_rows(rows_file(os.path.basename(path_s6), rows), out_s6x)
        check(name + " rc9", rc_s6x == 9, "rc=%s" % rc_s6x)
        check(name + " no out", not os.path.isfile(out_s6x))
    out_s6b = os.path.join(work, "s6_batch_again.json")
    run_rows(rows_file("rows_s6b.json", rows_s6), out_s6b)
    check("S6 deterministic", open(out_s6, "rb").read() == open(out_s6b, "rb").read())

    # Q group (20261213 u2 recheck): the attention queue, additive on the
    # batch summary.  Attention order = severity descending per the frozen
    # attention ladder, ties in input row order; flag-off bytes stay the
    # wave-1 contract.  Mixed six-row batch: row0 release, row1
    # spot-check (med default), row2 escalate, row3 spot-check (med
    # default), row4 full-audit, row5 SEAT-FAILED -> full-audit; expected
    # queue [2, 4, 5, 1, 3, 0].
    rows_q = [
        {"id": "q1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
        {"id": "q2", "verdict": "MATCH", "grade": "G2"},
        {"id": "q3", "verdict": "MISMATCH", "grade": "G1", "confidence": "LOW"},
        {"id": "q4", "verdict": "MATCH", "grade": "G1"},
        {"id": "q5", "verdict": "INSUFFICIENT", "grade": "G2"},
        {"id": "q6", "verdict": "seat_failed"},
    ]
    out_q_on = os.path.join(work, "q_on.json")
    out_q_off = os.path.join(work, "q_off.json")
    check("Q1 rc on", run_rows(rows_file("rows_q.json", rows_q), out_q_on, queue=True) == 0)
    check("Q2 rc off", run_rows(rows_file("rows_q_off.json", rows_q), out_q_off) == 0)
    doc_on = json.load(open(out_q_on, encoding="utf-8"))
    doc_off = json.load(open(out_q_off, encoding="utf-8"))
    check(
        "Q1 exact queue",
        doc_on["summary"]["attention_queue"] == [2, 4, 5, 1, 3, 0],
        str(doc_on["summary"].get("attention_queue")),
    )
    check(
        "Q6 seat-failed rides at full-audit severity",
        doc_on["summary"]["attention_queue"][1:3] == [4, 5]
        and doc_on["routes"][5]["route"] == "full-audit"
        and doc_on["routes"][4]["route"] == "full-audit",
        str(doc_on["summary"]["attention_queue"]),
    )
    check(
        "Q2 flag-off omission compat",
        "attention_queue" not in doc_off["summary"]
        and set(doc_off["summary"])
        == {"schema", "rows", "route_counts", "highest_scrutiny"},
        json.dumps(sorted(doc_off["summary"])),
    )
    check(
        "Q2 with-flag key set is additive superset",
        set(doc_on["summary"])
        == {"schema", "rows", "route_counts", "highest_scrutiny", "attention_queue"},
        json.dumps(sorted(doc_on["summary"])),
    )
    check(
        "Q2 routes untouched by the flag",
        doc_on["routes"] == doc_off["routes"]
        and doc_on["summary"]["rows"] == doc_off["summary"]["rows"]
        and doc_on["summary"]["route_counts"] == doc_off["summary"]["route_counts"]
        and doc_on["summary"]["highest_scrutiny"]
        == doc_off["summary"]["highest_scrutiny"],
        json.dumps(doc_on["routes"]),
    )
    out_q_again = os.path.join(work, "q_on_again.json")
    run_rows(rows_file("rows_q_again.json", rows_q), out_q_again, queue=True)
    check(
        "Q3 deterministic",
        open(out_q_on, "rb").read() == open(out_q_again, "rb").read(),
    )
    out_q_empty = os.path.join(work, "q_empty.json")
    rc_q_empty = run_rows(rows_file("rows_q_empty.json", []), out_q_empty, queue=True)
    doc_q_empty = json.load(open(out_q_empty, encoding="utf-8"))
    check(
        "Q4 empty batch empty queue",
        rc_q_empty == 0
        and doc_q_empty["summary"]["attention_queue"] == []
        and doc_q_empty["summary"]["highest_scrutiny"] is None,
        json.dumps(doc_q_empty["summary"]),
    )
    try:
        main(["--attention-queue"])
        check("Q5 rc2 without rows", False, "no SystemExit")
    except SystemExit as exc:
        check("Q5 rc2 without rows", exc.code == 2, "code=%s" % exc.code)
    ranks_q = [
        SCRUTINY_RANK[doc_on["routes"][i]["route"]]
        for i in doc_on["summary"]["attention_queue"]
    ]
    check(
        "Q7 severity non-increasing along the queue",
        ranks_q == sorted(ranks_q, reverse=True),
        str(ranks_q),
    )

    # C group (20261213 shared-rows round): the shared calibration rows
    # contract - one labeled rows json array feeds BOTH faces from the
    # same bytes.  Route side exercised through run_rows (the real CLI
    # path), score side through an in-process import of the sibling
    # prm_score.py (spec_by_filename, no sys.path mutation, no
    # subprocess - the face's dependency law stays intact).  Shared
    # five-row batch: judged rows carry confidence/id (route extras),
    # channel-tag route keys on two rows (a score key), a ref envelope
    # on the SEAT-FAILED row, which carries the explicit "grade": null
    # the shared dialect requires.
    import importlib.util

    score_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "prm_score.py"
    )
    score_mod = None
    try:
        spec_c = importlib.util.spec_from_file_location(
            "prm_score", score_path
        )
        score_mod = importlib.util.module_from_spec(spec_c)
        spec_c.loader.exec_module(score_mod)
    except OSError:
        pass
    check("C0 score face importable", score_mod is not None, score_path)
    if score_mod is not None:
        rows_c = [
            {"id": "c1", "verdict": "MATCH", "grade": "G1",
             "confidence": "HIGH", "label": True, "route": "seat"},
            {"id": "c2", "verdict": "MATCH", "grade": "G1",
             "label": False, "route": "mcp"},
            {"id": "c3", "verdict": "MISMATCH", "grade": "G2",
             "confidence": "LOW", "label": True},
            {"id": "c4", "verdict": "INSUFFICIENT", "grade": "G3",
             "label": False},
            {"id": "c5", "verdict": "seat_failed", "grade": None,
             "label": True, "ref": {"pack_ref": "packs/s7.pack.json"}},
        ]
        out_c_route = os.path.join(work, "c_route.json")
        rc_c = run_rows(rows_file("rows_c.json", rows_c), out_c_route)
        check("C1 rc", rc_c == 0, "rc=%s" % rc_c)
        doc_c = json.load(open(out_c_route, encoding="utf-8"))
        check(
            "C1 routes exact",
            [p["route"] for p in doc_c["routes"]]
            == ["release", "spot-check", "escalate", "full-audit",
                "full-audit"],
            str([p["route"] for p in doc_c["routes"]]),
        )
        check(
            "C1 summary exact",
            doc_c["summary"]["rows"] == 5
            and doc_c["summary"]["route_counts"]
            == {"release": 1, "spot-check": 1, "full-audit": 2,
                "escalate": 1},
            json.dumps(doc_c["summary"]),
        )
        # C2 the same bytes scored: calibration metrics and the per-route
        # channel split come off the identical file - one file, two
        # lenses.  The label-true c1 MATCH is a false green at rc0: bad
        # calibration is data, the route lines still route every row.
        payload_c = score_mod.build_score(rows_c)
        cs_c = payload_c["counts"]
        check(
            "C2 score metrics exact",
            cs_c["rows"] == 5
            and cs_c["decided"] == 3
            and cs_c["false_green"] == 1
            and cs_c["false_cut"] == 1
            and payload_c["summary"]["zero_tolerance_ok"] is False,
            json.dumps(payload_c["counts"]),
        )
        check(
            "C2 score reads channel tags",
            list(payload_c.get("per_route", {})) == ["mcp", "seat"],
            str(list(payload_c.get("per_route", {}))),
        )
        check(
            "C3 cross-face row join",
            doc_c["summary"]["rows"] == cs_c["rows"]
            and len(doc_c["routes"]) == cs_c["rows"],
            "%d vs %d" % (len(doc_c["routes"]), cs_c["rows"]),
        )
        # C4 score is blind to the route extras: stripping confidence/
        # id/ref off the shared rows scores byte-identical.
        stripped_c = [
            {k: v for k, v in row.items()
             if k not in ("confidence", "id", "ref")}
            for row in rows_c
        ]
        check(
            "C4 score ignores route extras",
            json.dumps(score_mod.build_score(stripped_c), sort_keys=True)
            == json.dumps(payload_c, sort_keys=True),
            json.dumps(cs_c),
        )
        # C5 route is blind to the score keys: stripping label/channel
        # route off the shared rows routes byte-identical (the route
        # extras confidence/id/ref stay - route reads confidence, unlike
        # the C4 score copy where they are the stripped side).
        stripped_c_route = [
            {k: v for k, v in row.items() if k not in ("label", "route")}
            for row in rows_c
        ]
        out_c_strip = os.path.join(work, "c_route_stripped.json")
        rc_c5 = run_rows(
            rows_file("rows_c_stripped.json", stripped_c_route), out_c_strip
        )
        check(
            "C5 route ignores score keys",
            rc_c5 == 0
            and open(out_c_route, "rb").read()
            == open(out_c_strip, "rb").read(),
            "rc=%s" % rc_c5,
        )
        # C6 the seam pinned: the route dialect omits the grade key on a
        # SEAT-FAILED row; route stays rc0 while score reds the very same
        # bytes - so the shared file must write "grade": null.
        rows_c6 = [
            {"verdict": "MATCH", "grade": "G1", "label": True},
            {"verdict": "seat_failed", "label": False},
        ]
        out_c6 = os.path.join(work, "c6_loose.json")
        check(
            "C6 route rc0 on grade-absent seat row",
            run_rows(rows_file("rows_c6.json", rows_c6), out_c6) == 0,
        )
        try:
            score_mod.build_score(rows_c6)
            check("C6 score reds grade-absent seat row", False,
                  "no ScoreRed")
        except score_mod.ScoreRed as red_c:
            check(
                "C6 score reds grade-absent seat row",
                any("row 1: grade missing" in m for m in red_c.messages),
                "; ".join(red_c.messages),
            )

    # AR group (20261213 u4 recheck): deterministic multi-candidate
    # arbitration (scrutiny-first) - the governing candidate is the row
    # carrying the most severe route present, ties in input row order;
    # flag-gated so the flag-off summary stays exactly the flag-off set.
    rows_ar = [
        {"id": "a1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
        {"id": "a2", "verdict": "INSUFFICIENT", "grade": "G3"},
        {"id": "a3", "verdict": "MISMATCH", "grade": "G2"},
    ]
    # AR1 pure contract: the unique escalate winner returned by payload
    # identity (the same dict the batch emitted), and the empty batch
    # arbitrates to None.
    doc_ar1 = build_batch(rows_ar)
    win_ar = arbitrate_routes(doc_ar1["routes"])
    check(
        "AR1 pure unique winner",
        win_ar is doc_ar1["routes"][2]
        and win_ar["row"] == 2
        and win_ar["id"] == "a3"
        and win_ar["route"] == "escalate",
        json.dumps(win_ar),
    )
    check("AR1b pure empty is None", arbitrate_routes([]) is None)
    # AR2 summary keys (flag on): governing_row/governing_id land after
    # highest_scrutiny in append-only order; counts and scrutiny
    # untouched.
    doc_ar2 = build_batch(rows_ar, arbitrate=True)
    s_ar2 = doc_ar2["summary"]
    check(
        "AR2 governing named",
        s_ar2["governing_row"] == 2
        and s_ar2["governing_id"] == "a3"
        and s_ar2["highest_scrutiny"] == "escalate"
        and s_ar2["rows"] == 3
        and list(s_ar2["route_counts"].values()) == [1, 0, 1, 1],
        json.dumps(s_ar2),
    )
    check(
        "AR2 key order append-only",
        list(s_ar2) == ["schema", "rows", "route_counts",
                        "highest_scrutiny", "governing_row",
                        "governing_id", "governing_ties",
                        "governing_margin"],
        str(list(s_ar2)),
    )
    # AR3 flag-off omission: without the flag the summary keeps exactly
    # the flag-off key set (no governing keys, no queue key).
    doc_ar3 = build_batch(rows_ar)
    check(
        "AR3 flag-off omission",
        set(doc_ar3["summary"]) == {"schema", "rows", "route_counts",
                                    "highest_scrutiny"},
        str(sorted(doc_ar3["summary"])),
    )
    # AR4 tie: two escalate rows resolve to the earliest input row, and
    # the flagged doc is byte-deterministic across rebuilds.
    rows_ar4 = [
        {"id": "e1", "verdict": "MISMATCH", "grade": "G1"},
        {"verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
        {"id": "e2", "verdict": "MISMATCH", "grade": "G3"},
    ]
    doc_ar4 = build_batch(rows_ar4, arbitrate=True)
    s_ar4 = doc_ar4["summary"]
    check(
        "AR4 tie earliest row",
        s_ar4["governing_row"] == 0
        and s_ar4["governing_id"] == "e1"
        and s_ar4["highest_scrutiny"] == "escalate",
        json.dumps(s_ar4),
    )
    doc_ar4b = build_batch(rows_ar4, arbitrate=True)
    check(
        "AR4b rebuild deterministic",
        json.dumps(doc_ar4, ensure_ascii=False)
        == json.dumps(doc_ar4b, ensure_ascii=False),
    )
    # AR5 no-id winner: governing_row set, governing_id null.
    doc_ar5 = build_batch(
        [{"verdict": "MISMATCH", "grade": "G2"}], arbitrate=True
    )
    check(
        "AR5 no-id winner",
        doc_ar5["summary"]["governing_row"] == 0
        and doc_ar5["summary"]["governing_id"] is None,
        json.dumps(doc_ar5["summary"]),
    )
    # AR6 empty batch with the flag: the null pair rides with the null
    # scrutiny ceiling (the empty-batch law, arbitrated form).
    doc_ar6 = build_batch([], arbitrate=True)
    s_ar6 = doc_ar6["summary"]
    check(
        "AR6 empty arbitration",
        s_ar6["governing_row"] is None
        and s_ar6["governing_id"] is None
        and s_ar6["highest_scrutiny"] is None
        and s_ar6["rows"] == 0,
        json.dumps(s_ar6),
    )
    # AR7 seat-failed governs: a batch of releases plus one seat failure
    # is arbitrated by the seat row at full-audit severity (the B2c
    # lift, now named by row; the seat row carries no id).
    doc_ar7 = build_batch(
        [
            {"id": "r1", "verdict": "MATCH", "grade": "G1",
             "confidence": "HIGH"},
            {"id": "r2", "verdict": "MATCH", "grade": "G1",
             "confidence": "HIGH"},
            {"verdict": "seat_failed"},
        ],
        arbitrate=True,
    )
    s_ar7 = doc_ar7["summary"]
    check(
        "AR7 seat-failed governs",
        s_ar7["governing_row"] == 2
        and s_ar7["governing_id"] is None
        and s_ar7["highest_scrutiny"] == "full-audit",
        json.dumps(s_ar7),
    )
    # AR8 CLI: --arbitrate without --rows is argparse rc2.
    try:
        main(["--arbitrate"])
        check("AR8 rc2 without rows", False, "no SystemExit")
    except SystemExit as exc:
        check("AR8 rc2 without rows", exc.code == 2, "code=%s" % exc.code)
    # AR9 CLI end-to-end: flag-on rc0, the --out doc summary carries the
    # governing pair, and the stdout summary line equals the doc
    # summary; the rerun is byte-identical.  main() reconfigures the
    # real stdout encoding at entry, so the capture buffer tolerates
    # reconfigure (a plain StringIO does not).
    class _CapOut(io.StringIO):
        def reconfigure(self, *args, **kwargs):
            pass

    path_ar9 = rows_file("rows_ar9.json", rows_ar)
    out_ar9 = os.path.join(work, "ar9.json")
    buf_ar9 = _CapOut()
    with contextlib.redirect_stdout(buf_ar9):
        rc_ar9 = main(["--rows", path_ar9, "--arbitrate", "--out", out_ar9])
    doc_ar9 = json.load(open(out_ar9, encoding="utf-8"))
    printed_ar9 = [
        line for line in buf_ar9.getvalue().splitlines() if line.strip()
    ]
    check(
        "AR9 rc and governing doc",
        rc_ar9 == 0
        and doc_ar9["summary"]["governing_row"] == 2
        and doc_ar9["summary"]["governing_id"] == "a3",
        "rc=%s" % rc_ar9,
    )
    check(
        "AR9 stdout summary equals doc summary",
        json.loads(printed_ar9[-1]) == doc_ar9["summary"],
        printed_ar9[-1][:160],
    )
    out_ar9b = os.path.join(work, "ar9b.json")
    buf_ar9b = _CapOut()
    with contextlib.redirect_stdout(buf_ar9b):
        main(["--rows", path_ar9, "--arbitrate", "--out", out_ar9b])
    check(
        "AR9b rerun deterministic",
        open(out_ar9, "rb").read() == open(out_ar9b, "rb").read(),
    )
    # AR10 queue seam: when both flags ride, the arbiter is the
    # attention_queue head - the severity-first laws pinned to agree.
    doc_ar10 = build_batch(rows_ar, queue=True, arbitrate=True)
    s_ar10 = doc_ar10["summary"]
    check(
        "AR10 arbiter is queue head",
        s_ar10["attention_queue"][0] == s_ar10["governing_row"] == 2
        and list(s_ar10) == ["schema", "rows", "route_counts",
                             "highest_scrutiny", "attention_queue",
                             "governing_row", "governing_id",
                             "governing_ties", "governing_margin"],
        json.dumps(s_ar10),
    )
    # AR11 (20261214 derive16 round, d1-prop-1): name the contest - the
    # governing tie set and the margin.  On the AR4 two-escalate tie
    # batch the contest is rows [0, 2] (ascending, the winner first) and
    # the runner-up (release, rank 0) sits 3 below the governing
    # severity (escalate, rank 3).
    check(
        "AR11 ties and margin on the tie batch",
        s_ar4["governing_ties"] == [0, 2]
        and s_ar4["governing_margin"] == 3
        and s_ar4["governing_ties"][0] == s_ar4["governing_row"],
        json.dumps({k: s_ar4.get(k) for k in
                    ("governing_row", "governing_ties",
                     "governing_margin")}),
    )
    # AR12 the mixed rows_ar batch: one escalate row wins so the tie is
    # just the winner, and the margin is one step (escalate rank 3 over
    # full-audit rank 2).
    check(
        "AR12 ties and margin on the mixed batch",
        s_ar2["governing_ties"] == [2]
        and s_ar2["governing_margin"] == 1
        and s_ar2["governing_margin"] >= 1,
        json.dumps({k: s_ar2.get(k) for k in
                    ("governing_row", "governing_ties",
                     "governing_margin")}),
    )
    # AR13 all-release batch: every routed row shares the governing
    # severity, so the tie is the whole batch and there is no runner-up
    # - margin null.
    rows_ar13 = [
        {"id": "w1", "verdict": "MATCH", "grade": "G1",
         "confidence": "HIGH"},
        {"id": "w2", "verdict": "MATCH", "grade": "G1",
         "confidence": "HIGH"},
    ]
    doc_ar13 = build_batch(rows_ar13, arbitrate=True)
    s_ar13 = doc_ar13["summary"]
    check(
        "AR13 all-release ties whole batch margin null",
        s_ar13["governing_row"] == 0
        and s_ar13["governing_ties"] == [0, 1]
        and s_ar13["governing_margin"] is None
        and s_ar13["highest_scrutiny"] == "release",
        json.dumps(s_ar13),
    )
    # AR14 empty batch: the tie set is [] and the margin null, riding
    # with the AR6 null governing pair (the empty-batch law, contest
    # form).
    check(
        "AR14 empty batch ties [] margin null",
        s_ar6["governing_ties"] == [] and s_ar6["governing_margin"] is None,
        json.dumps(s_ar6),
    )
    # AR15 GRID27 batch invariants (20261214 derive16 round): the whole
    # frozen grid arbitrated in one batch - ties[0] is the governing row
    # and the tie length equals route_counts[highest_scrutiny], the two
    # severity laws pinned to agree inside one summary line.
    doc_grid_ar = build_batch(
        [{"verdict": v, "grade": g, "confidence": c}
         for v, g, c in grid_cells],
        arbitrate=True,
    )
    s_grid_ar = doc_grid_ar["summary"]
    check(
        "AR15 grid27 batch ties invariants",
        s_grid_ar["governing_ties"][0] == s_grid_ar["governing_row"]
        and len(s_grid_ar["governing_ties"])
        == s_grid_ar["route_counts"][s_grid_ar["highest_scrutiny"]],
        json.dumps({"row": s_grid_ar["governing_row"],
                    "ties": s_grid_ar["governing_ties"]}),
    )
    doc_grid_ar_b = build_batch(
        [{"verdict": v, "grade": g, "confidence": c}
         for v, g, c in grid_cells],
        arbitrate=True,
    )
    check(
        "AR15b grid27 arbitrate rerun deterministic",
        json.dumps(doc_grid_ar, ensure_ascii=False)
        == json.dumps(doc_grid_ar_b, ensure_ascii=False),
    )

    print("prm_route selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM routing face (deterministic)")
    parser.add_argument("--verdict", choices=VERDICTS, help="judge verdict")
    parser.add_argument("--grade", choices=GRADES, help="judge grade")
    parser.add_argument("--confidence", choices=CONFIDENCES, default=None, help="judge confidence (default MED)")
    parser.add_argument("--out", help="additionally write the route json to this path")
    parser.add_argument("--chain-id", default="", help="envelope: chain id stamped into the route row ref block (caller data, never read by the decision)")
    parser.add_argument("--step-no", default="", help="envelope: chain step number stamped into the route row ref block")
    parser.add_argument("--pack-md5", default="", help="envelope: the pack md5 content key (prm_pack summary line) stamped into the route row ref block")
    parser.add_argument("--pack-ref", default="", help="envelope: emitted pack path stamped into the route row ref block (what a full-audit or spot-check hop reads)")
    parser.add_argument("--rows", help="batch form: route every row of this json array file ({verdict, grade, confidence?, id?, ref?}) and append one route-count summary line")
    parser.add_argument("--attention-queue", action="store_true", help="batch form: with --rows, the summary additionally carries attention_queue - row indices in deterministic attention order (severity descending per the frozen attention ladder, ties in input row order); requires --rows")
    parser.add_argument("--arbitrate", action="store_true", help="batch form: with --rows, the summary additionally carries governing_row/governing_id - deterministic multi-candidate arbitration (scrutiny-first): the row carrying the most severe route governs, ties in input row order; plus governing_ties (rows at the governing severity, ascending) and governing_margin (severity gap to the runner-up, null when none); requires --rows")
    parser.add_argument("--selftest", action="store_true", help="walk the frozen decision table and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if args.rows:
        if args.verdict or args.grade or args.confidence:
            parser.error("--rows is mutually exclusive with --verdict/--grade/--confidence")
        return run_rows(args.rows, args.out, queue=args.attention_queue,
                        arbitrate=args.arbitrate)
    if args.attention_queue:
        parser.error("--attention-queue requires --rows (batch form)")
    if args.arbitrate:
        parser.error("--arbitrate requires --rows (batch form)")
    if not args.verdict or not args.grade:
        parser.error("--verdict and --grade are required unless --selftest")
    ref = {}
    for field, value in zip(REF_FIELDS, (args.chain_id, args.step_no,
                                         args.pack_md5, args.pack_ref)):
        if value == "":
            continue
        if not value.strip():
            parser.error("--%s must be a non-empty string when provided"
                         % field.replace("_", "-"))
        ref[field] = value
    return run(args.verdict, args.grade,
               args.confidence or DEFAULT_CONFIDENCE, args.out, ref=ref or None)


if __name__ == "__main__":
    sys.exit(main())
