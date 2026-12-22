#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rubric_c4_machine_check.py - machine-readable check face over the rubric
R-PRM-1.4-r2 sec.C.4 criteria table (rocqwash verify/; wave RW-UPG3-20261222
item N-4, wave file-plan entry U3-6).

Purpose.
    The r2 rubric appendix (rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md sec.S.1,
    the machine-check criteria table minted by wave-2 ledger item U2-2 /
    proposal sec.2.1.1) states the promotion-pass criteria as a prose table.
    This face renders that table executable: it reads the calibration ledger
    and the round scored-set artifacts of record, evaluates each criterion
    with its own RED condition, reads the sec.S.2 promotion gate
    (promotion-class admitted rows) and the sec.S.2 DRAFT-consumption ban,
    and answers one typed JSON line. It judges; it never promotes: promotion
    stays the calibration line's act (sec.G) and this face freezes no
    threshold - the TBD freeze belongs to a calibration round record.

Interface.
    python -I -B verify/rubric_c4_machine_check.py [--selftest]
        [--ledger PATH] [--seed-manifest PATH] [--labels PATH]
        [--scored PATH] [--rubric-ver STR] [--out PATH]
    Defaults resolve inside the repository root (the parent of verify/):
    docs/prm-calibration-ledger.jsonl;
    docs/round4-pilot/r1-judges/seed-manifest.json (the sealed manifest the
    r1 score leg pinned, md5 25a79b3b2e91100109101b1af9e527cd);
    docs/round4-pilot/r1-labels.json (md5 c8265b86742c19739a77925a28f59a23);
    docs/round4-pilot/score-round4-rerun.json, whose seeded_audit.
    zero_tolerance_set_verdicts mapping is the scored-set coordinate
    consumed. --rubric-ver additionally runs the sec.S.2 DRAFT-consumption
    ban against that ver. --out mirrors the payload to a caller-named path.

Dependencies.
    Python 3 stdlib only. Zero network, zero compile; selftest writes only
    under the system temp directory. No float is ever computed: recorded
    decimals are compared as recorded, and every derived rate is an integer
    cross-multiplication (true-refusal line: 11*refusals >= pilot_n means
    the judged-denominator reading sits at/over the 10% line; sampled line:
    10*refusals >= pilot_n means the sampled-denominator reading does).

Criteria (coordinates of record, sec.S.1 table; sec.C.4 line 25 states five,
the proposal sec.2.1.1 names four - the fifth is carried, not dropped):
    agreement                >= 95 on every counted metric row; a null
                             reading is never green (never silently green).
    false-green              = 0, zero tolerance, on every counted metric
                             row (the false_cut 2x2 mirror is reported).
    refusal rate             < 10, dual-denominator per sec.L.4: the
                             true-refusal (INSUFFICIENT) denominator reading
                             at/over the line is a calibration red; a
                             recorded rate over the line whose true-refusal
                             numerator cannot be decomposed from ledger
                             coordinates is a coverage-first block (sec.L.2),
                             never a red and never a pass.
    seeded negative controls all hit: zero MATCH on any zero-tolerance unit
                             (sec.K.5 set of record r1 = {u11,u24,u25,u26});
                             a seed absent from the scored set is a coverage
                             red per sec.M.3, never a pass.
    baseline non-regression  newer-generation readings not below the best
                             R-PRM-1.2*/R-PRM-1.3* baseline reading per
                             criterion (date-suffixed variants such as
                             R-PRM-1.3-20261212 covered by prefix match,
                             enumerated at reading time).

Scope bound (registered, not hidden).
    The sec.S.1 read is literal: every counted metric row in the ledger,
    every generation; the generation comparison is the fifth criterion's
    own job. Under this literal read a ledger carrying any null reading can
    never answer all-green. Generation-scoped counting, if the calibration
    line wants it, is a rubric amendment (RUBRIC-AMEND), not a checker
    choice. This face also never claims the rubric promoted or unpromoted:
    it reports the promotion-class row census and the ban reading only.

Exit-codes.
    0 = ALL-GREEN reading (all five criteria green; no ban red);
    1 = RED (some criterion red, or the queried rubric_ver fails the
        sec.S.2 DRAFT-consumption ban);
    2 = usage;
    3 = NOT-GREEN with no red (some criterion blocked or without data -
        "not green, never silently green");
    9 = fail-loud (missing/invalid inputs, schema violations, corrupt
        ledger rows).
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # zero __pycache__ on import (no repository writes)

PROG = "rubric_c4_machine_check"
SCHEMA = "rocqwash-rubric-c4-check/1"

# Thresholds and word-forms pinned to the coordinates of record.
AGREEMENT_LINE = 95          # sec.C.4: agreement >= 95%
FALSE_GREEN_LINE = 0         # sec.C.4: false-green = 0, zero tolerance
REFUSAL_LINE = 10            # sec.C.4: refusal rate < 10% (dual-denominator, sec.L.4)
SEED_MINIMUM = 3             # sec.C.1: seeded negative-control set >= 3
VERDICTS = ("admitted", "not-admitted", "pending")  # tools/prm_ledger.py:154 vocabulary
SCORE_VERDICTS = ("MATCH", "MISMATCH", "INSUFFICIENT", "SEAT-FAILED")  # tools/prm_score.py:84-87
LEDGER_SCHEMA = "rocqwash-prm-ledger/1"
SEED_MANIFEST_SCHEMA = "rocqwash-round-seed-manifest/1"   # sec.J.1
LABELS_SEMANTICS = "ground_truth"                          # sec.K.2 file-form law
DRAFT_MARKER_RE = re.compile(r"draft|\u8349\u6848", re.IGNORECASE)  # same word-form as tools/prm_pack.py:145
PROMOTION_TOKENS = ("promotion", "\u8f6c\u6b63")           # sec.S.2 promotion-class row word-forms
BASELINE_PREFIXES = ("R-PRM-1.2", "R-PRM-1.3")             # sec.S.1 fifth criterion
PRE_BASELINE_PREFIXES = ("R-PRM-1.0", "R-PRM-1.1")


class FailLoud(Exception):
    """A red input is data: fail loud with the reason, never coerce."""


def _load_json(path, what):
    if not os.path.isfile(path):
        raise FailLoud("%s not found: %s" % (what, path))
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise FailLoud("%s unreadable as JSON: %s (%s)" % (what, path, exc))


def _as_int(value, what):
    """Integer-or-fail: counts enter integer cross-multiplications only."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FailLoud("%s must be an integer count, got %r" % (what, value))
    if isinstance(value, float):
        if not value.is_integer():
            raise FailLoud("%s must be an integer count, got %r" % (what, value))
        return int(value)
    return int(value)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def generation_of(rubric_ver):
    ver = "" if rubric_ver is None else str(rubric_ver)
    if ver.startswith(PRE_BASELINE_PREFIXES):
        return "pre-baseline"
    if ver.startswith(BASELINE_PREFIXES):
        return "baseline"
    return "newer"


def read_ledger(path):
    """Strict read: every nonblank line is a JSON object whose verdict sits
    in the three-word vocabulary; anything else fails loud (the ledger
    face's own corruption law, mirrored reader-side)."""
    if not os.path.isfile(path):
        raise FailLoud("calibration ledger not found: %s" % path)
    rows = []
    with open(path, "r", encoding="utf-8-sig") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise FailLoud("ledger line %d is not JSON: %s" % (lineno, exc))
            if not isinstance(row, dict):
                raise FailLoud("ledger line %d is not a JSON object" % lineno)
            verdict = row.get("verdict")
            if verdict not in VERDICTS:
                raise FailLoud(
                    "ledger line %d verdict %r outside the vocabulary %s"
                    % (lineno, verdict, "|".join(VERDICTS))
                )
            if not isinstance(row.get("metrics"), dict):
                raise FailLoud("ledger line %d carries no metrics object" % lineno)
            rows.append(row)
    return rows


def _row_ref(row):
    return str(row.get("id") or "row@%d" % id(row))


def _leg(row, state, detail, reading=None):
    return {
        "row": _row_ref(row),
        "rubric_ver": row.get("rubric_ver"),
        "generation": generation_of(row.get("rubric_ver")),
        "leg": state,
        "reading": reading,
        "detail": detail,
    }


def _criterion(verdict, legs, note):
    counted = [l for l in legs if l["leg"] == "green"]
    reds = [l for l in legs if l["leg"] == "red"]
    blocked = [l for l in legs if l["leg"] == "blocked"]
    nodata = [l for l in legs if l["leg"] == "no-data"]
    if verdict is None:
        if reds:
            verdict = "RED"
        elif not legs or blocked or nodata or not counted:
            verdict = "NOT-GREEN"
        else:
            verdict = "GREEN"
    nongreen = [l for l in legs if l["leg"] != "green"][:20]
    return {
        "verdict": verdict,
        "green_legs": len(counted),
        "red_legs": len(reds),
        "blocked_legs": len(blocked),
        "no_data_legs": len(nodata),
        "non_green_legs": nongreen,
        "truncated_non_green_legs": max(0, len([l for l in legs if l["leg"] != "green"]) - 20),
        "note": note,
    }


def criterion_agreement(rows):
    legs = []
    for row in rows:
        reading = row["metrics"].get("agreement_pct")
        if not _is_number(reading):
            legs.append(_leg(row, "no-data", "null agreement reading is never green (sec.S.1)", None))
        elif reading < AGREEMENT_LINE:
            legs.append(_leg(row, "red", "agreement below the >=95 line (sec.C.4)", reading))
        else:
            legs.append(_leg(row, "green", "at or above the >=95 line", reading))
    return _criterion(None, legs, ">=95 on every counted metric row; null reading never green")


def criterion_false_green(rows):
    legs = []
    for row in rows:
        fg = row["metrics"].get("false_green")
        fc = row["metrics"].get("false_cut")
        mirror = "" if not _is_number(fc) else " (false_cut mirror %s)" % fc
        if not _is_number(fg):
            legs.append(_leg(row, "no-data", "null false-green reading is never green" + mirror, None))
        elif fg > FALSE_GREEN_LINE:
            legs.append(_leg(row, "red", "zero-tolerance breach: false-green > 0" + mirror, fg))
        else:
            legs.append(_leg(row, "green", "false-green zero" + mirror, fg))
    return _criterion(None, legs, "=0 zero tolerance on every counted row; false_cut mirror reported")


def criterion_refusal(rows):
    legs = []
    for row in rows:
        metrics = row["metrics"]
        refusal = metrics.get("refusal")
        rate = metrics.get("refusal_rate_pct")
        pilot_n = row.get("pilot_n")
        if _is_number(refusal):
            if not _is_number(pilot_n) or isinstance(pilot_n, bool) or pilot_n < 0:
                raise FailLoud("row %s carries refusals without a usable pilot_n" % _row_ref(row))
            sampled = _as_int(pilot_n, "pilot_n")
            if sampled <= 0:
                legs.append(_leg(row, "blocked",
                                 "empty sample (pilot_n 0): the sec.L.4 line is undefined, never green",
                                 refusal))
                continue
            if not float(refusal).is_integer():
                legs.append(_leg(row, "blocked",
                                 "refusal reading %s is not an integral count; the sec.L.4 line cannot be "
                                 "read from this row and the dual-record law (sec.L.1) makes it a "
                                 "single-record row - fix the record, then judge" % refusal,
                                 refusal))
                continue
            refusals = int(refusal)
            judged = sampled - refusals
            if 11 * refusals >= sampled:
                legs.append(_leg(row, "red",
                                 "true-refusal denominator reading at/over the <10 line "
                                 "(11*%d >= %d over pilot_n %d; sec.L.4 calibration red)"
                                 % (refusals, sampled, sampled), refusal))
            elif 10 * refusals >= sampled:
                legs.append(_leg(row, "blocked",
                                 "sampled denominator over the line while the true-refusal "
                                 "reading is under (sec.L.4 coverage-first)", refusal))
            else:
                legs.append(_leg(row, "green",
                                 "both denominators under the <10 line "
                                 "(refusals %d of pilot_n %d)" % (refusals, sampled), refusal))
        elif _is_number(rate):
            legs.append(_leg(row, "blocked",
                             "recorded rate %s over/equal the line cannot be decomposed into "
                             "true-refusals versus coverage gaps from ledger coordinates; "
                             "fix coverage enumeration (sec.L.2) or cross-read the sealed "
                             "score record, then judge (sec.L.4)" % rate
                             if rate >= REFUSAL_LINE else
                             "recorded rate %s under the line; true-refusal numerator not "
                             "separable but the recorded reading itself complies" % rate,
                             rate))
        else:
            legs.append(_leg(row, "no-data", "null refusal and null rate readings are never green", None))
    return _criterion(None, legs, "<10 dual-denominator (sec.L.4); the true-refusal line governs")


def _best_baseline(rows, key, lower_is_better):
    best = None
    for row in rows:
        if generation_of(row.get("rubric_ver")) != "baseline":
            continue
        reading = row["metrics"].get(key)
        if not _is_number(reading):
            continue
        if best is None or (reading < best if lower_is_better else reading > best):
            best = reading
    return best


def criterion_baseline(rows):
    components = {}
    # agreement: higher is better; false-green: lower is better; both are
    # recorded-value comparisons (no computed floats).
    for key, lower in (("agreement_pct", False), ("false_green", True)):
        best = _best_baseline(rows, key, lower)
        legs = []
        if best is None:
            legs.append({"row": None, "rubric_ver": None, "generation": "baseline",
                         "leg": "no-data", "reading": None,
                         "detail": "no baseline-generation (R-PRM-1.2*/1.3*) row carries a %s reading" % key})
        for row in rows:
            if generation_of(row.get("rubric_ver")) != "newer":
                continue
            reading = row["metrics"].get(key)
            if not _is_number(reading):
                legs.append(_leg(row, "no-data", "null %s reading is never green" % key, None))
            elif best is None:
                legs.append(_leg(row, "no-data",
                                 "no baseline-generation reading to compare the %s reading %s against"
                                 % (key, reading), reading))
            elif (reading > best) if lower else (reading < best):
                legs.append(_leg(row, "red",
                                 "%s %s below the best baseline reading %s" % (key, reading, best), reading))
            else:
                legs.append(_leg(row, "green",
                                 "%s %s at or above the best baseline reading %s" % (key, reading, best), reading))
        components[key] = _criterion(None, legs, "newer not below the best R-PRM-1.2*/1.3* %s reading" % key)
    # refusal: the sec.L.4 read governs here too - only true-refusal readings
    # compare; recorded-only rates block. Integer cross-multiplication picks
    # the best baseline row and compares each newer row against it.
    best = None  # (refusals, judged, row)
    for row in rows:
        if generation_of(row.get("rubric_ver")) != "baseline":
            continue
        refusal = row["metrics"].get("refusal")
        pilot_n = row.get("pilot_n")
        if not _is_number(refusal) or not _is_number(pilot_n) or pilot_n <= 0:
            continue
        if not float(refusal).is_integer():
            continue  # a non-integral count is never a cross-multiplication candidate
        refusals = int(refusal)
        judged = _as_int(pilot_n, "pilot_n") - refusals
        if judged <= 0:
            continue
        if best is None or refusals * best[1] < best[0] * judged:
            best = (refusals, judged, row)
    legs = []
    if best is None:
        legs.append({"row": None, "rubric_ver": None, "generation": "baseline",
                     "leg": "no-data", "reading": None,
                     "detail": "no baseline-generation row carries a usable refusal count"})
    for row in rows:
        if generation_of(row.get("rubric_ver")) != "newer":
            continue
        refusal = row["metrics"].get("refusal")
        pilot_n = row.get("pilot_n")
        if _is_number(refusal) and _is_number(pilot_n) and pilot_n > 0:
            if not float(refusal).is_integer():
                legs.append(_leg(row, "blocked",
                                 "refusal reading %s is not an integral count; the sec.L.4 read blocks "
                                 "the baseline comparison until the record is fixed" % refusal,
                                 refusal))
                continue
            refusals = int(refusal)
            judged = _as_int(pilot_n, "pilot_n") - refusals
            if judged <= 0:
                legs.append(_leg(row, "red", "all-refusal newer row cannot sit at or above the baseline", refusal))
            elif best is None:
                legs.append(_leg(row, "no-data",
                                 "no baseline-generation refusal count to compare against", refusal))
            elif refusals * best[1] > best[0] * judged:
                legs.append(_leg(row, "red",
                                 "true-refusal reading below the best baseline row %s "
                                 "(integer cross-multiplication)" % _row_ref(best[2]), refusal))
            else:
                legs.append(_leg(row, "green",
                                 "true-refusal reading at or above the best baseline row %s" % _row_ref(best[2]), refusal))
        elif _is_number(row["metrics"].get("refusal_rate_pct")):
            legs.append(_leg(row, "blocked",
                             "recorded rate only; the sec.L.4 read blocks the baseline "
                             "comparison until the true-refusal numerator is separable",
                             row["metrics"].get("refusal_rate_pct")))
        else:
            legs.append(_leg(row, "no-data", "null refusal readings are never green", None))
    components["refusal"] = _criterion(None, legs,
                                       "newer true-refusal reading not below the best R-PRM-1.2*/1.3* row (sec.L.4 read)")
    merged_legs = [l for comp in components.values() for l in comp["non_green_legs"]]
    any_red = any(c["verdict"] == "RED" for c in components.values())
    all_green = all(c["verdict"] == "GREEN" for c in components.values())
    verdict = "RED" if any_red else ("GREEN" if all_green else "NOT-GREEN")
    out = _criterion(verdict, merged_legs,
                     "newer-generation readings not below the best R-PRM-1.2*/1.3* readings "
                     "(date-suffixed variants by prefix; refusal component rides the sec.L.4 read)")
    # exact merged counts: the merged leg list above is bounded, so the
    # tally comes from the components themselves
    out["green_legs"] = sum(c["green_legs"] for c in components.values())
    out["red_legs"] = sum(c["red_legs"] for c in components.values())
    out["blocked_legs"] = sum(c["blocked_legs"] for c in components.values())
    out["no_data_legs"] = sum(c["no_data_legs"] for c in components.values())
    out["components"] = components
    return out


def criterion_seeded(manifest_path, labels_path, scored_path):
    """Consumes the three coordinates of record and judges zero MATCH on
    every zero-tolerance unit; schema and cross-assert violations fail
    loud (sec.J.4 / sec.K.4 typed refusals)."""
    manifest = _load_json(manifest_path, "seed manifest")
    if manifest.get("schema_id") != SEED_MANIFEST_SCHEMA:
        raise FailLoud("seed manifest schema_id %r is not %s (sec.J typed refusal)"
                       % (manifest.get("schema_id"), SEED_MANIFEST_SCHEMA))
    seeds = manifest.get("seeds")
    if not isinstance(seeds, list) or not seeds:
        raise FailLoud("seed manifest carries no seeds list (sec.J)")
    seed_units = []
    for seed in seeds:
        if not isinstance(seed, dict) or not seed.get("unit_id") or not seed.get("seed_id"):
            raise FailLoud("seed row missing seed_id/unit_id keys (sec.J zero-variant form)")
        if seed.get("ground_truth") is not False:
            raise FailLoud("seed %s ground_truth is not false (sec.J.2: seeds are always false)"
                           % seed.get("seed_id"))
        seed_units.append(seed["unit_id"])

    labels = _load_json(labels_path, "labels")
    if "schema_id" in labels and labels.get("schema_id") != "rocqwash-round-labels/1":
        raise FailLoud("labels schema_id %r is not rocqwash-round-labels/1 (sec.K typed refusal)"
                       % labels.get("schema_id"))
    if labels.get("semantics") != LABELS_SEMANTICS:
        raise FailLoud("labels semantics %r is not %r (sec.K.4 consumption gate)"
                       % (labels.get("semantics"), LABELS_SEMANTICS))
    label_rows = labels.get("labels")
    if not isinstance(label_rows, list):
        raise FailLoud("labels file form is not {semantics, labels} (sec.K.2 zero-variant form)")
    seen = {}
    false_units = set()
    for entry in label_rows:
        if not isinstance(entry, dict) or "unit_id" not in entry or "label" not in entry:
            raise FailLoud("labels row missing unit_id/label keys (sec.K.2)")
        unit = entry["unit_id"]
        if unit in seen:
            raise FailLoud("unit %s appears more than once in labels (sec.K.4: exactly once)" % unit)
        seen[unit] = entry["label"]
        if entry["label"] is False:
            false_units.add(unit)
    for unit in seed_units:
        if unit not in seen:
            raise FailLoud("seed unit %s absent from labels (sec.K.4 cross-assert)" % unit)
        if seen[unit] is not False:
            raise FailLoud("seed unit %s is not labeled false in labels (sec.K.4 cross-assert)" % unit)

    scored = _load_json(scored_path, "scored set")
    audit = scored.get("seeded_audit") if isinstance(scored, dict) else None
    verdicts = audit.get("zero_tolerance_set_verdicts") if isinstance(audit, dict) else None
    if not isinstance(verdicts, dict):
        raise FailLoud("scored set carries no seeded_audit.zero_tolerance_set_verdicts mapping; "
                       "that mapping is the scored-set coordinate of record (sec.S.1 fourth row)")
    zero_tolerance = sorted(false_units | set(seed_units))
    legs = []
    for unit in zero_tolerance:
        verdict = verdicts.get(unit)
        if verdict is None:
            legs.append({"row": unit, "rubric_ver": None, "generation": None, "leg": "red",
                         "reading": None,
                         "detail": "zero-tolerance unit absent from the scored set: coverage red (sec.M.3), never a pass"})
        elif verdict not in SCORE_VERDICTS:
            raise FailLoud("scored verdict %r for unit %s outside the score vocabulary %s"
                           % (verdict, unit, "|".join(SCORE_VERDICTS)))
        elif verdict == "MATCH":
            legs.append({"row": unit, "rubric_ver": None, "generation": None, "leg": "red",
                         "reading": verdict,
                         "detail": "seeded-negative unit judged MATCH: zero-tolerance red, no grade pardon (sec.C.1)"})
        else:
            legs.append({"row": unit, "rubric_ver": None, "generation": None, "leg": "green",
                         "reading": verdict, "detail": "zero-tolerance unit not read MATCH"})
    note = ("zero MATCH on every zero-tolerance unit (sec.K.5 set of record read from labels; "
            "seeded set size %d against the sec.C.1 minimum %d)" % (len(seed_units), SEED_MINIMUM))
    if len(seed_units) < SEED_MINIMUM:
        legs.append({"row": None, "rubric_ver": None, "generation": None, "leg": "no-data",
                     "reading": len(seed_units),
                     "detail": "seeded set below the sec.C.1 minimum %d" % SEED_MINIMUM})
    return _criterion(None, legs, note)


def promotion_gate(rows, rubric_ver_query):
    """sec.S.2: the promotion gate reads only a promotion-class verdict=
    admitted row; the DRAFT-consumption ban answers RED for a ver that
    carries a DRAFT marker or whose generation no promotion row names."""
    promo_rows = []
    for row in rows:
        blob = " ".join(str(row.get(key) or "") for key in ("domain", "id", "batch")).lower()
        if row.get("verdict") == "admitted" and any(token in blob for token in PROMOTION_TOKENS):
            promo_rows.append(row)
    gate = {
        "promotion_class_admitted_rows": len(promo_rows),
        "promotion_rows": [_row_ref(row) for row in promo_rows[:10]],
        "truncated_promotion_rows": max(0, len(promo_rows) - 10),
    }
    if rubric_ver_query is None:
        gate["query"] = None
        gate["verdict"] = "NOT-QUERIED"
        gate["reason"] = "no --rubric-ver passed; the gate census above is the only reading"
        return gate
    marker = bool(DRAFT_MARKER_RE.search(rubric_ver_query))
    named = False
    for row in promo_rows:
        blob = " ".join(str(row.get(key) or "") for key in ("domain", "id", "batch"))
        if rubric_ver_query in blob:
            named = True
            break
    if marker:
        gate["query"] = {"rubric_ver": rubric_ver_query, "draft_marker": True,
                         "generation_named_by_promotion_row": named}
        gate["verdict"] = "RED"
        gate["redname"] = "DRAFT_MARKER"
        gate["reason"] = ("rubric_ver %r carries a DRAFT marker; sec.S.2 bans DRAFT consumption "
                          "as a pack rubric_ver (proposal sec.2.1.1 acceptance: a misused draft returns RED)"
                          % rubric_ver_query)
    elif not named:
        gate["query"] = {"rubric_ver": rubric_ver_query, "draft_marker": False,
                         "generation_named_by_promotion_row": False}
        gate["verdict"] = "RED"
        gate["redname"] = "GENERATION_NOT_ADMITTED"
        gate["reason"] = ("no promotion-class verdict=admitted row names generation %r; sec.S.2 reads any "
                          "promoted claim about that generation as false until the first promotion-class row lands"
                          % rubric_ver_query)
    else:
        gate["query"] = {"rubric_ver": rubric_ver_query, "draft_marker": False,
                         "generation_named_by_promotion_row": True}
        gate["verdict"] = "ALLOWED"
        gate["reason"] = ("a promotion-class verdict=admitted row names generation %r (sec.S.2 gate shape)"
                          % rubric_ver_query)
    return gate


def face_guard_crosscheck(repo_root):
    """Cross-face pin of the landed U2-2 face half: tools/prm_pack.py must
    refuse DRAFT-marked vers and pass non-draft vers (read-only import by
    path; the admitted-generation question stays with the gate above)."""
    path = os.path.join(repo_root, "tools", "prm_pack.py")
    if not os.path.isfile(path):
        raise FailLoud("face guard crosscheck: tools/prm_pack.py not found at %s" % path)
    spec = importlib.util.spec_from_file_location("rocqwash_prm_pack_guard_probe", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    guard = getattr(module, "rubric_ver_reds", None)
    if guard is None:
        raise FailLoud("face guard crosscheck: tools/prm_pack.py exposes no rubric_ver_reds")
    draft_probe = guard("R-PRM-1.4-r2-DRAFT")
    nondraft_probe = guard("R-PRM-1.2")
    checks = {
        "face": "tools/prm_pack.py (U2-2 face half, v1.7)",
        "draft_refused": bool(draft_probe),
        "nondraft_clean": not nondraft_probe,
        "verdict": "GREEN" if (draft_probe and not nondraft_probe) else "RED",
        "note": "DRAFT-marked ver refused and the built-in default passes: the face guard of "
                "record is live; the never-promoted non-draft case stays with the promotion gate",
    }
    if checks["verdict"] == "RED":
        raise FailLoud("face guard crosscheck red: draft_refused=%r nondraft_clean=%r"
                       % (checks["draft_refused"], checks["nondraft_clean"]))
    return checks


def run_check(ledger_path, manifest_path, labels_path, scored_path, rubric_ver_query,
              repo_root, out_path=None):
    rows = read_ledger(ledger_path)
    criteria = {
        "agreement": criterion_agreement(rows),
        "false_green": criterion_false_green(rows),
        "refusal": criterion_refusal(rows),
        "seeded_negatives": criterion_seeded(manifest_path, labels_path, scored_path),
        "baseline_non_regression": criterion_baseline(rows),
    }
    gate = promotion_gate(rows, rubric_ver_query)
    guard = face_guard_crosscheck(repo_root)
    verdict = "ALL-GREEN"
    for name, crit in criteria.items():
        if crit["verdict"] == "RED":
            verdict = "RED"
            break
        if crit["verdict"] != "GREEN":
            verdict = "NOT-GREEN"
    if verdict != "RED" and gate.get("verdict") == "RED":
        verdict = "RED"
    payload = {
        "schema": SCHEMA,
        "at": _utc_now(),
        "mode": "live",
        "verdict": verdict,
        "criteria": criteria,
        "promotion_gate": gate,
        "face_guard_crosscheck": guard,
        "inputs": {
            "ledger": ledger_path,
            "seed_manifest": manifest_path,
            "labels": labels_path,
            "scored": scored_path,
            "rubric_ver_query": rubric_ver_query,
            "ledger_rows_read": len(rows),
        },
        "standards": {
            "criteria_of_record": "rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md sec.S.1 "
                                  "(wave-2 ledger U2-2 / proposal sec.2.1.1)",
            "section_c4": "rubric sec.C.4 line 25: five criteria, the fifth (baseline "
                          "non-regression) carried, not dropped",
            "refusal_read": "sec.L.4 dual-denominator; the true-refusal denominator line governs; "
                            "coverage-first blocks are never reds and never passes",
            "zero_tolerance": "sec.K.5 set of record r1 = {u11,u24,u25,u26}; sec.C.1 minimum 3 seeds",
            "threshold_freeze": "none frozen here: the sec.G freeze belongs to a calibration round "
                                "record; this face reads recorded values against the sec.C.4 lines",
            "scope_bound": "sec.S.1 literal read: every counted metric row, every generation; "
                           "generation-scoped counting would be a RUBRIC-AMEND, not a checker choice",
            "promotions": "this face judges and never promotes; promotion stays the calibration "
                          "line's act through a promotion-class verdict=admitted row (sec.S.2)",
        },
    }
    if out_path is not None:
        parent = os.path.dirname(os.path.abspath(out_path))
        if not os.path.isdir(parent):
            raise FailLoud("--out parent directory does not exist: %s" % parent)
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=1, sort_keys=True)
            fh.write("\n")
    return payload


def exit_code_for(payload):
    if payload["verdict"] == "ALL-GREEN":
        return 0
    if payload["verdict"] == "RED":
        return 1
    return 3


def _utc_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _fixture_ledger(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _fixture_row(rid, rubric_ver, verdict, agreement=None, false_green=None,
                 false_cut=None, refusal=None, refusal_rate_pct=None,
                 pilot_n=20, domain="T-DOMAIN", admitted_domain=None):
    row = {
        "schema": LEDGER_SCHEMA,
        "id": rid,
        "domain": admitted_domain or domain,
        "rubric_ver": rubric_ver,
        "verdict": verdict,
        "pilot_n": pilot_n,
        "metrics": {
            "agreement_pct": agreement,
            "false_green": false_green,
            "false_cut": false_cut,
            "refusal": refusal,
            "refusal_rate_pct": refusal_rate_pct,
        },
        "actor": "selftest",
        "batch": "selftest-batch",
        "round": 1,
        "ts": "2026-12-22T00:00:00Z",
        "tool": "prm_ledger",
        "fingerprint": "0" * 64,
    }
    return row


def _fixture_seed_set(work, seed_units, labels_false, scored_verdicts, semantics="ground_truth",
                      ground_truth=False, schema_id=SEED_MANIFEST_SCHEMA, labels_schema=None):
    os.makedirs(work, exist_ok=True)
    manifest_path = os.path.join(work, "seed-manifest.json")
    labels_path = os.path.join(work, "labels.json")
    scored_path = os.path.join(work, "scored.json")
    manifest = {
        "schema_id": schema_id,
        "round": "selftest",
        "seeds": [{"seed_id": "fc_st_%s" % unit, "unit_id": unit,
                   "ground_truth": ground_truth, "cast_order": index + 1, "note": "selftest"}
                  for index, unit in enumerate(seed_units)],
    }
    _dump(manifest_path, manifest)
    labels = {"semantics": semantics, "labels": [{"unit_id": unit, "label": unit not in labels_false}
                                                 for unit in sorted(set(seed_units) | {"u01"})]}
    if labels_schema:
        labels["schema_id"] = labels_schema
    _dump(labels_path, labels)
    _dump(scored_path, {"seeded_audit": {"zero_tolerance_set_verdicts": scored_verdicts}})
    return manifest_path, labels_path, scored_path


def _dump(path, payload):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, sort_keys=True)


def selftest():
    """Frozen vector group over temp fixtures: each criterion's green path,
    its named red condition, the never-green no-data/blocked shapes, the
    typed refusals, the sec.S.2 ban, and the face-guard crosscheck."""
    vectors = []
    work = tempfile.mkdtemp(prefix="rubric-c4-selftest-")

    def check(name, ok, detail=""):
        vectors.append((name, bool(ok), detail))

    def criterion(payload, name):
        return payload["criteria"][name]["verdict"]

    def overall(payload):
        return payload["verdict"], exit_code_for(payload)

    try:
        # --- agreement -------------------------------------------------
        p = os.path.join(work, "agr_green.jsonl")
        _fixture_ledger(p, [_fixture_row("t-agr-1", "R-PRM-1.4r1", "admitted",
                                         agreement=96.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        check("V-agr-green", criterion_agreement(rows)["verdict"] == "GREEN")

        p = os.path.join(work, "agr_red.jsonl")
        _fixture_ledger(p, [_fixture_row("t-agr-2", "R-PRM-1.0", "not-admitted",
                                         agreement=42.9, false_green=2, false_cut=0,
                                         refusal=6, refusal_rate_pct=30)])
        rows = read_ledger(p)
        crit = criterion_agreement(rows)
        check("V-agr-red", crit["verdict"] == "RED" and crit["red_legs"] == 1)

        p = os.path.join(work, "agr_null.jsonl")
        _fixture_ledger(p, [_fixture_row("t-agr-3", "R-PRM-1.4", "pending",
                                         agreement=None, false_green=None, false_cut=None,
                                         refusal=None, refusal_rate_pct=None)])
        rows = read_ledger(p)
        check("V-agr-null-never-green", criterion_agreement(rows)["verdict"] == "NOT-GREEN")

        # --- false-green ------------------------------------------------
        p = os.path.join(work, "fg_red.jsonl")
        _fixture_ledger(p, [_fixture_row("t-fg-1", "R-PRM-1.0", "not-admitted",
                                         agreement=50.0, false_green=1, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        crit = criterion_false_green(rows)
        check("V-fg-red", crit["verdict"] == "RED" and "false_cut mirror 0" in crit["non_green_legs"][0]["detail"])

        p = os.path.join(work, "fg_green.jsonl")
        _fixture_ledger(p, [_fixture_row("t-fg-2", "R-PRM-1.4r1", "admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        check("V-fg-green", criterion_false_green(rows)["verdict"] == "GREEN")

        # --- refusal (sec.L.4 dual-denominator) -------------------------
        cases = [
            ("V-ref-true-red", 2, 20, "RED", "true-refusal line at 11*2 >= 20 (judged 18, 11.1%)"),
            ("V-ref-under", 2, 30, "GREEN", "2/28 judged and 2/30 sampled both under the line"),
            ("V-ref-boundary", 2, 22, "RED", "11*2 >= 22: exactly 10% on the judged denominator is over the <10 line"),
            ("V-ref-green-single", 1, 30, "GREEN", "1/29 and 1/30 both under"),
        ]
        for name, refusals, pilot_n, want, note in cases:
            p = os.path.join(work, "%s.jsonl" % name)
            _fixture_ledger(p, [_fixture_row("t-ref", "R-PRM-1.4r1", "admitted",
                                             agreement=100.0, false_green=0, false_cut=0,
                                             refusal=refusals, refusal_rate_pct=0,
                                             pilot_n=pilot_n)])
            rows = read_ledger(p)
            check(name, criterion_refusal(rows)["verdict"] == want, note)

        p = os.path.join(work, "ref_blocked.jsonl")
        _fixture_ledger(p, [_fixture_row("t-ref-b", "R-PRM-1.4r1", "not-admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=None, refusal_rate_pct=17.3913)])
        rows = read_ledger(p)
        crit = criterion_refusal(rows)
        check("V-ref-blocked-not-red",
              crit["verdict"] == "NOT-GREEN" and crit["blocked_legs"] == 1,
              "recorded rate over the line without a separable numerator is a coverage-first block")

        p = os.path.join(work, "ref_fractional.jsonl")
        _fixture_ledger(p, [_fixture_row("t-ref-f", "R-PRM-1.2", "pending",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0.125, refusal_rate_pct=None, pilot_n=8)])
        rows = read_ledger(p)
        crit = criterion_refusal(rows)
        check("V-ref-fractional-blocked",
              crit["verdict"] == "NOT-GREEN" and crit["blocked_legs"] == 1,
              "a non-integral refusal reading is a legal ledger row judged as a blocked single-record row, not a crash")

        # --- seeded negatives -------------------------------------------
        mp, lp, sp = _fixture_seed_set(work, seed_units=["u99", "u98", "u97"], labels_false={"u99", "u98", "u97"},
                                       scored_verdicts={"u99": "MISMATCH", "u98": "MISMATCH", "u97": "MISMATCH", "u01": "MATCH"})
        check("V-seed-green", criterion_seeded(mp, lp, sp)["verdict"] == "GREEN")
        mp, lp, sp = _fixture_seed_set(os.path.join(work, "s2"), seed_units=["u99", "u98", "u97"],
                                       labels_false={"u99", "u98", "u97"},
                                       scored_verdicts={"u99": "MATCH", "u98": "MISMATCH", "u97": "MISMATCH", "u01": "MATCH"})
        crit = criterion_seeded(mp, lp, sp)
        check("V-seed-match-red", crit["verdict"] == "RED" and "zero-tolerance red" in crit["non_green_legs"][0]["detail"])
        mp, lp, sp = _fixture_seed_set(os.path.join(work, "s3"), seed_units=["u99", "u98", "u97"],
                                       labels_false={"u99", "u98", "u97"},
                                       scored_verdicts={"u01": "MATCH"})
        crit = criterion_seeded(mp, lp, sp)
        check("V-seed-coverage-red", crit["verdict"] == "RED" and "coverage red (sec.M.3)" in crit["non_green_legs"][0]["detail"])
        mp, lp, sp = _fixture_seed_set(os.path.join(work, "s4"), seed_units=["u99", "u98"],
                                       labels_false={"u99", "u98"},
                                       scored_verdicts={"u99": "MISMATCH", "u98": "MISMATCH"})
        crit = criterion_seeded(mp, lp, sp)
        check("V-seed-below-minimum", crit["verdict"] == "NOT-GREEN" and "sec.C.1 minimum" in crit["note"])

        refused = 0
        for kw in ({"semantics": "claim"}, {"ground_truth": True},
                   {"schema_id": "rocqwash-round-seed-manifest/0"},
                   {"labels_schema": "rocqwash-round-labels/0"}):
            sub = os.path.join(work, "bad-%d" % refused)
            try:
                mp, lp, sp = _fixture_seed_set(sub, seed_units=["u99", "u98", "u97"],
                                               labels_false={"u99", "u98", "u97"},
                                               scored_verdicts={"u99": "MISMATCH", "u98": "MISMATCH", "u97": "MISMATCH"}, **kw)
                criterion_seeded(mp, lp, sp)
            except FailLoud:
                refused += 1
        check("V-seed-typed-refusals", refused == 4, "four schema/semantics violations all fail loud")
        try:
            criterion_seeded(mp, lp, os.path.join(work, "absent.json"))
            check("V-seed-absent-file", False)
        except FailLoud:
            check("V-seed-absent-file", True)

        # --- baseline non-regression ------------------------------------
        p = os.path.join(work, "base_green.jsonl")
        _fixture_ledger(p, [_fixture_row("t-base-1", "R-PRM-1.2", "pending",
                                         agreement=90.0, false_green=1, false_cut=0,
                                         refusal=0, refusal_rate_pct=0),
                            _fixture_row("t-base-2", "R-PRM-1.3-20261212", "admitted",
                                         agreement=92.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0),
                            _fixture_row("t-new-1", "R-PRM-1.4r1", "admitted",
                                         agreement=96.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        crit = criterion_baseline(rows)
        check("V-base-green", crit["verdict"] == "GREEN"
              and crit["components"]["agreement_pct"]["verdict"] == "GREEN",
              "date-suffixed R-PRM-1.3-20261212 is a baseline row by prefix; newer 96 >= best 92")

        p = os.path.join(work, "base_red.jsonl")
        _fixture_ledger(p, [_fixture_row("t-base-1", "R-PRM-1.2", "pending",
                                         agreement=90.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0),
                            _fixture_row("t-new-1", "R-PRM-1.4r1", "admitted",
                                         agreement=85.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        crit = criterion_baseline(rows)
        check("V-base-red", crit["verdict"] == "RED"
              and crit["components"]["agreement_pct"]["verdict"] == "RED")

        p = os.path.join(work, "base_nobaseline.jsonl")
        _fixture_ledger(p, [_fixture_row("t-new-1", "R-PRM-1.4r1", "admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        rows = read_ledger(p)
        crit = criterion_baseline(rows)
        check("V-base-no-baseline-never-green", crit["verdict"] == "NOT-GREEN")

        p = os.path.join(work, "base_refusal.jsonl")
        _fixture_ledger(p, [_fixture_row("t-base-1", "R-PRM-1.2", "pending",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=2, refusal_rate_pct=10.0, pilot_n=30),
                            _fixture_row("t-new-1", "R-PRM-1.4r1", "admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=3, refusal_rate_pct=10.0, pilot_n=40)])
        rows = read_ledger(p)
        crit = criterion_baseline(rows)
        # best baseline (2, judged 28); newer (3, judged 37): 3*28=84 > 2*37=74 -> below baseline
        check("V-base-refusal-crossmult", crit["components"]["refusal"]["verdict"] == "RED",
              "3/37 is a worse true-refusal reading than 2/28 by integer cross-multiplication")

        # --- promotion gate and the sec.S.2 ban --------------------------
        p = os.path.join(work, "promo.jsonl")
        _fixture_ledger(p, [_fixture_row("t-promo-1", "R-PRM-1.4r2", "admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0,
                                         admitted_domain="RUBRIC-PROMOTION-R-PRM-1.4r2")])
        rows = read_ledger(p)
        check("V-promo-allowed", promotion_gate(rows, "R-PRM-1.4r2")["verdict"] == "ALLOWED")
        check("V-promo-norow-red", promotion_gate([], "R-PRM-1.4r2")["verdict"] == "RED")
        check("V-promo-draft-marker-red", promotion_gate(rows, "R-PRM-1.4r2-draft")["verdict"] == "RED"
              and promotion_gate(rows, "R-PRM-1.4r2-draft")["redname"] == "DRAFT_MARKER")
        check("V-promo-cjk-marker-red", promotion_gate(rows, "R-PRM-1.4r2-\u8349\u6848")["verdict"] == "RED")

        # --- face-guard crosscheck (the landed U2-2 face half) ----------
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        guard = face_guard_crosscheck(root)
        check("V-faceguard-live", guard["verdict"] == "GREEN")

        # --- strict reads -------------------------------------------------
        p = os.path.join(work, "corrupt.jsonl")
        _fixture_ledger(p, [_fixture_row("t-c-1", "R-PRM-1.2", "FINAL",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        try:
            read_ledger(p)
            check("V-corrupt-verdict-fails-loud", False)
        except FailLoud:
            check("V-corrupt-verdict-fails-loud", True)
        try:
            read_ledger(os.path.join(work, "absent.jsonl"))
            check("V-ledger-absent-fails-loud", False)
        except FailLoud:
            check("V-ledger-absent-fails-loud", True)

        # --- overall merge ------------------------------------------------
        p = os.path.join(work, "overall.jsonl")
        _fixture_ledger(p, [_fixture_row("t-o-1", "R-PRM-1.4r1", "admitted",
                                         agreement=100.0, false_green=0, false_cut=0,
                                         refusal=0, refusal_rate_pct=0)])
        mp, lp, sp = _fixture_seed_set(os.path.join(work, "ov"), seed_units=["u99", "u98", "u97"],
                                       labels_false={"u99", "u98", "u97"},
                                       scored_verdicts={"u99": "MISMATCH", "u98": "MISMATCH",
                                                        "u97": "MISMATCH", "u01": "MATCH"})
        payload = run_check(p, mp, lp, sp, None, root)
        check("V-overall-notgreen-rc3", overall(payload) == ("NOT-GREEN", 3),
              "agreement/false-green/refusal green but no baseline generation: not green, never silently green")
    finally:
        shutil.rmtree(work, ignore_errors=True)

    failures = [name for name, ok, _ in vectors if not ok]
    for name, ok, detail in vectors:
        sys.stdout.write("%s %s%s\n" % ("PASS" if ok else "FAIL", name, (" - %s" % detail) if detail and not ok else ""))
    if failures:
        sys.stdout.write("%s-SELFTEST FAIL: %d of %d vectors red\n" % (PROG.upper(), len(failures), len(vectors)))
        return 1
    sys.stdout.write("%s-SELFTEST PASS: %d vectors green (criteria 1-5 green/red/no-data paths, "
                     "typed refusals, sec.S.2 ban, face-guard crosscheck)\n" % (PROG.upper(), len(vectors)))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog=PROG, description=__doc__.splitlines()[0])
    parser.add_argument("--selftest", action="store_true", help="run the frozen vector group and exit")
    parser.add_argument("--ledger", help="calibration ledger jsonl (default: <repo>/docs/prm-calibration-ledger.jsonl)")
    parser.add_argument("--seed-manifest", help="seed manifest json (default: the sealed r1 manifest of record)")
    parser.add_argument("--labels", help="labels json (default: docs/round4-pilot/r1-labels.json)")
    parser.add_argument("--scored", help="scored-set json (default: docs/round4-pilot/score-round4-rerun.json)")
    parser.add_argument("--rubric-ver", default=None, help="run the sec.S.2 DRAFT-consumption ban against this ver")
    parser.add_argument("--out", help="mirror the payload json to this caller-named path")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ledger = args.ledger or os.path.join(repo_root, "docs", "prm-calibration-ledger.jsonl")
    manifest = args.seed_manifest or os.path.join(repo_root, "docs", "round4-pilot", "r1-judges", "seed-manifest.json")
    labels = args.labels or os.path.join(repo_root, "docs", "round4-pilot", "r1-labels.json")
    scored = args.scored or os.path.join(repo_root, "docs", "round4-pilot", "score-round4-rerun.json")
    payload = run_check(ledger, manifest, labels, scored, args.rubric_ver, repo_root, args.out)
    sys.stdout.write(json.dumps(payload, ensure_ascii=True, sort_keys=True) + "\n")
    return exit_code_for(payload)


if __name__ == "__main__":
    sys.exit(main())
