#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""numeric_probe.py - exact-arithmetic re-verification gate for claimed
numerical verifications (the CP1989-style stdlib exact gate face).

Purpose.  Reads a claim file (JSON array; rows carry id, kind, statement,
  source_anchor plus the kind's discriminating fields: rational-bound
  carries left/right/op; interval-containment carries interval, an
  object with exactly the keys x/lo/hi; transcendental-plan carries
  target; gcd-eq carries left (a p/q fraction string naming the exact
  written integer pair) and right (the claimed gcd as an exact integer
  point); non-integer carries value (one entry)) and mechanically
  re-verifies each claim with Fraction exact
  arithmetic: rational-bound executes A < B / A <= B / A = B / A > B /
  A >= B under the declared operator table (<, <=, =, >, >=; word
  aliases lt, le, eq, gt, ge, ==; > and >= are the direct spellings of
  the reversed comparison, which keeps parsing as <= with the sides
  swapped); interval-containment executes x in [lo, hi];
  transcendental-plan (zeta/theta/psi/ln) emits a bound-discipline
  verification plan and returns PLANNED (the honest plan-only face,
  never a fabricated numeric verdict); gcd-eq executes
  gcd(|p|, |q|) == n on the WRITTEN pair (a normalized fraction would
  erase the pair, so the left side must be a p/q string and the right
  side an exact integer point, never a band); non-integer executes
  "the exact written value is not an integer" on the recovered value
  ((lo+hi)/2, exact Fraction arithmetic).  The ceil/floor bracket
  idiom: N = ceil(x) casts as the two-row pair (N-1 < x, x < N).
  Entries parse to closed rational
  intervals: "p/q" an exact point; a decimal with d written fraction
  digits carries value +/- 10^-d/2 (explicit precision k overrides d; a
  bare integer is exact).  Numbers that fail to parse land honest
  UNPARSED rows, including an integer literal over the interpreter
  digit limit (CPython int_max_str_digits, 4300 by default): the typed
  row names the limit and the measured digit counts instead of a raw
  traceback.  Verdicts PASS / FAIL / PLANNED / UNPARSED; one JSON
  report line, every top-level key but schema and scan_face wrapped
  {"value", "basis"}, scan_face stating coverage and blind spots (the
  tree_audit shape).  --ledger-out PATH additionally writes the report
  rows as a rocqwash-probe-ledger/1 records shell, the shape the
  chain_graph face consumes: one record per claim keyed by row id
  (duplicate ids take a numeric suffix in file order), each record
  carrying rc (0 for a PASS/PLANNED row, 1 for a FAIL/UNPARSED row),
  verdict (verbatim), missing (the missing-field name captured from an
  UNPARSED basis, else null) and red (the row basis for a red row, else
  the empty string).
Interface.  python -I tools/numeric_probe.py --claim CLAIMS.json [--out
  OUT.json] [--ledger-out LEDGER.json] | --selftest.  rc 0 iff no FAIL
  and no UNPARSED row; rc 1 names every red row on stderr as
  "red row <ordinal>/<total>: id=<id> kind=<kind>" BEFORE the report
  dump, so a multi-row caller localizes each red without re-parsing the
  report (fail loud) and rc 1 also covers an --out/--ledger-out write
  failure; rc 2 usage (missing --claim, flag conflicts, unreadable
  path).
Dependencies.  Python 3 stdlib only (argparse, fractions, io, json, os,
  re, shutil, sys, tempfile); zero floats, zero subprocess, zero
  network; zero writes beyond the caller-named --out/--ledger-out.
Evidence.  --selftest runs the frozen vector group in-process on
  synthetic claim files (parse, executed comparison, interval, plan,
  UNPARSED, ledger-shell, shape and rc faces) and prints "[SELFTEST]
  numeric_probe green: <frozen count> vector(s), 0 fail".
Exit-codes.  0 green; 1 red (selftest red, FAIL/UNPARSED rows, --out or --ledger-out write failure); 2 usage.
"""

import argparse
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
from fractions import Fraction

TOOL = "numeric_probe"
REPORT_SCHEMA = "rocqwash-numeric-probe/1"
LEDGER_SCHEMA = "rocqwash-probe-ledger/1"
V_PASS = "PASS"
V_FAIL = "FAIL"
V_PLAN = "PLANNED"
V_UNPARSED = "UNPARSED"
K_RB = "rational-bound"
K_IC = "interval-containment"
K_TP = "transcendental-plan"
K_GCD = "gcd-eq"
K_NI = "non-integer"
# The frozen selftest vector count (the CP1989 exact-gate precedent: the
# count itself is a frozen vector; drift in either direction turns the
# selftest red).  53 -> 57 at PRM-FBUP-20261220: +3 for the UPG-9 group
# (ne operator, denominator echo, mis-shape lock) and +1 for the UPG-11
# band-recast hint vector.  57 -> 70 at PRM-FBUP2-20261221: +3 for the
# U2-8 digit-limit group (typed p/q guard, typed decimal guard, small
# literal control), +7 for the U2-9 kind group (gcd pass/fail/two
# UNPARSED shapes, non-integer pass/fail, unknown-kind vocabulary line),
# +2 for the U2-10 rc1 stderr group (ordinal+kind localization line, both
# reds named on a two-red file), +1 for the ceil-bracket idiom line on
# the face description.
SELFTEST_VECTOR_COUNT = 70


def _digit_limit_reason(exc, *digit_groups):
    """Typed parse-fail reason for an int() conversion over the
    interpreter's digit limit (U2-8).

    CPython 3.11+ caps int(string) at int_max_str_digits (4300 by
    default) with a ValueError; the raw traceback taught nothing at the
    face boundary (ZB53:20/ZB60:12/ZB57:19).  The typed reason names the
    cause and every operand's measured digit count.  Raising the global
    limit is deliberately NOT done (unbounded memory exposure, rejected
    by the cluster seat)."""
    try:
        cap = sys.get_int_max_str_digits()
    except AttributeError:
        cap = 4300
    counts = ", ".join("%d digit(s)" % len(g) for g in digit_groups)
    return (
        "integer literal over the interpreter digit limit "
        "(CPython int_max_str_digits, %d by default): %s (%s); split or "
        "pre-reduce the literal to ingest" % (cap, exc, counts)
    )

# Accepted operator spellings, mapped onto the executed comparison keys.
# ">" and ">=" are the direct spellings of the reversed comparison (the
# z1 precedent wrote that comparison as <= with the sides swapped; that
# flipped-argument form keeps parsing unchanged).  "ne" (spellings !=,
# <>, ne) certifies inequality only when the two bands are disjoint,
# executed as the exact disjunction lt OR gt; touching or overlapping
# bands cannot certify difference and stay red.  Anything outside this
# table is an UNPARSED row, never a guess.
OPS = {"<": "lt", "lt": "lt", "<=": "le", "le": "le",
       ">": "gt", "gt": "gt", ">=": "ge", "ge": "ge",
       "=": "eq", "==": "eq", "eq": "eq",
       "!=": "ne", "<>": "ne", "ne": "ne"}

# Entry grammar (declared face): a fraction "p/q" (denominator nonzero) is
# an exact point; a decimal with an integer part and d written fraction
# digits is the written value carried as a band value +/- 10^-d/2; an
# integer with no fraction digits is an exact point (an explicit
# "precision": k entry-object field overrides d for either form).  The
# exponent form ("1e-3") is not in the grammar and parses as UNPARSED.
FRAC_RE = re.compile(r"\A([+-]?\d+)/(\d+)\Z")
DEC_RE = re.compile(r"\A([+-]?)(\d+)(?:\.(\d*))?\Z")

# Transcendental symbol tokens recognized in a transcendental-plan target.
# Each match adds the plan's bound-discipline step for that symbol family;
# the scan is a token scan over the verbatim target string, nothing more.
PLAN_SYMBOLS = [
    ("zeta", re.compile(r"zeta|\u03b6", re.I)),
    ("theta", re.compile(r"theta|\u03b8", re.I)),
    ("psi", re.compile(r"psi|\u03c8", re.I)),
    ("ln", re.compile(r"\bln\b|\blog\b", re.I)),
    ("exp", re.compile(r"\bexp\b", re.I)),
    ("trig", re.compile(r"\b(?:sin|cos|tan)\b", re.I)),
    ("pi", re.compile(r"\bpi\b|\u03c0", re.I)),
    ("euler_gamma", re.compile(r"\bgamma\b|euler.?gamma|\u03b3", re.I)),
]

# Per-symbol bound-discipline steps of the verification plan (the plan's
# mechanical content: what to compute, with which wall discipline).  These
# are plan steps, not computations: the probe executes no transcendental
# arithmetic of its own (stdlib scope), so nothing here is a verdict.
PLAN_STEPS = {
    "zeta": (
        "zeta(s): evaluate through the Dirichlet eta transform (terms "
        "1/n^s with alternating signs, the eta tail bounded by its "
        "next-term magnitude for Re(s) > 0) or an Euler-Maclaurin "
        "expansion with a stated remainder majorant; the tail bound must "
        "be a hand-derived rational inequality, never a numeric spot check"
    ),
    "theta": (
        "theta: evaluate the defining series under directed rounding at "
        "declared precision >= 50 digits; convert each partial result to "
        "rational walls lo/hi by rounding down/up; the Taylor/Lagrange "
        "remainder that justifies the wall gap is recorded as an explicit "
        "rational inequality"
    ),
    "psi": (
        "psi: evaluate through its defining series or functional equation "
        "under directed rounding at declared precision >= 50 digits; "
        "rational wall pairs lo/hi per value; the remainder bound feeding "
        "the walls is recorded as an explicit rational inequality"
    ),
    "ln": (
        "ln: evaluate via the decimal module at declared precision >= 50 "
        "digits with directed rounding (one wall pass rounding down, one "
        "rounding up); record the argument-reduction identity used and "
        "its rational-inequality remainder bound"
    ),
    "exp": (
        "exp: evaluate via the decimal module at declared precision >= 50 "
        "digits with directed rounding; the alternating-series remainder "
        "majorant that bounds the wall gap is recorded as an explicit "
        "rational inequality"
    ),
    "trig": (
        "trig: evaluate via argument reduction to [-pi/4, pi/4] and the "
        "Taylor series under directed rounding at declared precision "
        ">= 50 digits; pi itself enters as the exact-rational wall pair "
        "produced by the plan's pi step, never as a float literal"
    ),
    "pi": (
        "pi: produce exact rational walls via a Machin-family series "
        "(pi = 16*atan(1/5) - 4*atan(1/239)); the alternating arctan "
        "tail is bounded by its next term, giving walls whose gap is an "
        "explicit rational inequality; consume pi only as this wall pair"
    ),
    "euler_gamma": (
        "euler gamma: evaluate through the digamma limit psi(n+1) - ln(n) "
        "under directed rounding at declared precision >= 50 digits; the "
        "harmonic/ln tail majorant is recorded as an explicit rational "
        "inequality before the walls are accepted"
    ),
}

PLAN_GENERIC = (
    "no approved high-precision transcendental backend exists in stdlib "
    "scope: every numeric face of this target is planned, not judged; the "
    "plan is the deliverable until a backend ticket lands, and no numeric "
    "verdict is fabricated for it"
)

PLAN_NONE_NOTE = (
    "no transcendental symbol token was detected in the target string; "
    "state the symbol set explicitly before this plan can name steps"
)


def parse_entry(entry):
    """Parse one numeric entry into a closed rational interval.

    Returns (lo, hi, basis, None) on success or (None, None, None, reason)
    on a parse failure.  lo/hi are Fractions; basis states the parse face
    precisely enough to re-derive both walls by hand.
    """
    precision = None
    if isinstance(entry, dict):
        extra = set(entry) - {"value", "precision"}
        if extra:
            return None, None, None, (
                "entry object carries unexpected keys: %s" % sorted(extra))
        value = entry.get("value")
        precision = entry.get("precision")
        if precision is not None and (
                isinstance(precision, bool) or not isinstance(precision, int)
                or precision < 0):
            return None, None, None, (
                "declared precision must be a non-negative integer, got %r"
                % (precision,))
    elif isinstance(entry, str):
        value = entry
    else:
        return None, None, None, (
            "entry is neither a string nor a {value, precision} object: %r"
            % (entry,))

    if not isinstance(value, str):
        return None, None, None, "entry value must be a string, got %r" % (value,)
    text = value.strip()

    m = FRAC_RE.match(text)
    if m:
        try:
            num = int(m.group(1))
            den = int(m.group(2))
        except ValueError as exc:
            # U2-8: the oversized exact p/q entry lands a typed UNPARSED
            # row naming the digit-limit cause and the measured digit
            # counts, never a raw traceback at the face boundary.
            return None, None, None, _digit_limit_reason(exc, m.group(1),
                                                         m.group(2))
        if den == 0:
            return None, None, None, "fraction denominator is zero: '%s'" % text
        point = Fraction(num, den)  # normalized face of the same rational
        return point, point, (
            "exact rational point %s (entry '%s')" % (point, text)), None

    m = DEC_RE.match(text)
    if m:
        sign = -1 if m.group(1) == "-" else 1
        int_part = m.group(2)
        frac = m.group(3) or ""
        try:
            digits_value = int(int_part + frac)
        except ValueError as exc:
            return None, None, None, _digit_limit_reason(
                exc, int_part, frac)
        value_frac = Fraction(sign * digits_value, 10 ** len(frac))
        declared = len(frac) if precision is None else precision
        if declared > 0:
            half = Fraction(1, 2 * 10 ** declared)
            lo = value_frac - half
            hi = value_frac + half
            return lo, hi, (
                "decimal '%s', declared precision %d, band [%s, %s] "
                "(value %s +/- %s)" % (text, declared, lo, hi, value_frac,
                                       half)), None
        return value_frac, value_frac, (
            "exact integer point %s (entry '%s')" % (value_frac, text)), None

    return None, None, None, (
        "entry is neither a p/q fraction nor a plain decimal: '%s'" % text)


def execute_cmp(lo_a, hi_a, lo_b, hi_b, op_key):
    """Execute one exact comparison of the two entry bands; no floats.

    gt/ge mirror lt/le with the band roles kept in place: a strict > is
    certified only when lo(A) clears hi(B) with a positive gap (touching
    bands stay red, exactly as strict < refuses them), and >= accepts
    the touching case exactly as <= does.  ne is the exact rational
    disjunction lt OR gt: difference is certified only when the bands
    are disjoint (A entirely below B or A entirely above B); touching
    bands cannot certify difference and stay red.
    """
    if op_key == "lt":
        ok = hi_a < lo_b
        cmp_basis = "executed hi(A)=%s < lo(B)=%s -> %s" % (hi_a, lo_b,
                                                            str(ok).lower())
    elif op_key == "le":
        ok = hi_a <= lo_b
        cmp_basis = "executed hi(A)=%s <= lo(B)=%s -> %s" % (hi_a, lo_b,
                                                             str(ok).lower())
    elif op_key == "gt":
        ok = lo_a > hi_b
        cmp_basis = "executed lo(A)=%s > hi(B)=%s -> %s" % (lo_a, hi_b,
                                                            str(ok).lower())
    elif op_key == "ge":
        ok = lo_a >= hi_b
        cmp_basis = "executed lo(A)=%s >= hi(B)=%s -> %s" % (lo_a, hi_b,
                                                             str(ok).lower())
    elif op_key == "ne":
        below = hi_a < lo_b
        above = lo_a > hi_b
        ok = below or above
        cmp_basis = ("executed disjoint-band inequality hi(A)=%s < lo(B)=%s "
                     "or lo(A)=%s > hi(B)=%s -> %s"
                     % (hi_a, lo_b, lo_a, hi_b, str(ok).lower()))
    else:  # eq: exact-point equality only; banded entries cannot certify it
        ok = (lo_a == hi_a == lo_b == hi_b)
        cmp_basis = ("executed exact-point equality A=[%s, %s] B=[%s, %s] "
                     "-> %s" % (lo_a, hi_a, lo_b, hi_b, str(ok).lower()))
    return (V_PASS if ok else V_FAIL), cmp_basis


def execute_contain(lo_x, hi_x, lo_iv, hi_iv):
    """Execute the exact containment of the x band inside [lo_iv, hi_iv]."""
    ok = (lo_iv <= lo_x) and (hi_x <= hi_iv)
    cmp_basis = "executed %s <= %s and %s <= %s -> %s" % (lo_iv, lo_x, hi_x,
                                                          hi_iv,
                                                          str(ok).lower())
    return (V_PASS if ok else V_FAIL), cmp_basis


def build_plan(target):
    """Build the transcendental-plan verification plan for a target string.

    Mechanical content: a token scan over the verbatim target names the
    symbol families, and each named family gets its bound-discipline step.
    The plan computes nothing: the walls it calls for would be produced by
    the recorded discipline and then fed to the rational-bound gate.
    """
    steps = []
    for name, rx in PLAN_SYMBOLS:
        if rx.search(target):
            steps.append({"symbol": name, "step": PLAN_STEPS[name]})
    plan = {
        "compute": [
            "cast every rational literal of the target to Fraction exactly",
            "for each symbol occurrence below, produce exact rational wall "
            "pairs lo/hi by the named bound discipline (directed rounding "
            "at declared precision >= 50 digits, the remainder majorant "
            "recorded as an explicit rational inequality)",
            "feed the resulting wall pairs to the rational-bound gate: the "
            "final comparison is executed by exact Fraction arithmetic "
            "(this tool's rational-bound face), never by floats",
        ],
        "bound_discipline": steps,
        "symbols_detected": [s["symbol"] for s in steps],
        "artifacts": [
            "one rational wall pair per computed side, recorded as exact "
            "p/q strings with the declared precision and the remainder "
            "bound that justifies each gap",
            "one executed comparison row per final inequality, with the "
            "exact comparison recorded in the row basis",
        ],
        "out_of_scope": PLAN_GENERIC,
    }
    if not steps:
        plan["bound_discipline"].append({"symbol": "(none)",
                                         "step": PLAN_NONE_NOTE})
    return plan


def _unparsed(rid, kind, statement, anchor, reason):
    """One honest UNPARSED row: the parse reason rides in the basis."""
    return {
        "id": rid,
        "kind": kind,
        "statement": statement,
        "verdict": V_UNPARSED,
        "basis": reason,
        "source_anchor": anchor,
    }


def _denominator_note(entry):
    """Echo-only basis note naming the parsed power-of-ten denominator.

    When a rational-bound entry's written denominator is a pure power of
    ten (a p/q fraction like x/10^n, or a decimal with d fraction digits,
    written denominator 10^d), the note names the parsed exponent so a
    hand-typed zero-run scale is a one-look check instead of a digit
    count.  Pure integer arithmetic (the power-of-ten test strips
    trailing zeros); zero effect on any verdict.
    """
    if isinstance(entry, dict):
        entry = entry.get("value")
    if not isinstance(entry, str):
        return ""
    m = FRAC_RE.match(entry.strip())
    if m:
        den = int(m.group(2))
        if den <= 1:
            return ""
        exponent = 0
        while den % 10 == 0:
            den //= 10
            exponent += 1
        if den != 1:
            return ""
        return " (denominator 10^%d, exponent %d)" % (exponent, exponent)
    m = DEC_RE.match(entry.strip())
    if m:
        digits = len(m.group(3) or "")
        if digits > 0:
            return " (denominator 10^%d, exponent %d)" % (digits, digits)
    return ""


def _band_recast_hint(entry):
    """Echo-only FAIL-basis hint for a decimal-spelled bound (UPG-11).

    A decimal entry with d written fraction digits carries the
    +/- 10^-d/2 band exactly as documented, and a strict comparison
    against an exact point can then FAIL as a casting lesson.  The hint
    names the recast (p/q exact point when the bound is exact) so the
    caller saves the round trip.  Zero verdict change; band semantics
    stay untouched.
    """
    if isinstance(entry, dict):
        entry = entry.get("value")
    if isinstance(entry, str) and DEC_RE.match(entry.strip()):
        digits = len(DEC_RE.match(entry.strip()).group(3) or "")
        if digits > 0:
            return ("; recast hint: the decimal-spelled bound carried the "
                    "+/- 10^-%d/2 band; recast the bound as a p/q exact "
                    "point if the bound is exact" % digits)
    return ""


def probe_row(index, item):
    """Probe one claim object; returns one report row."""
    if not isinstance(item, dict):
        return _unparsed("(row %d)" % (index + 1), None, None, None,
                         "claim row is not a JSON object: %r" % (item,))
    rid = item["id"] if isinstance(item.get("id"), str) \
        else "(row %d)" % (index + 1)
    kind = item.get("kind") if isinstance(item.get("kind"), str) else None
    statement = item.get("statement") \
        if isinstance(item.get("statement"), str) else None
    anchor = item.get("source_anchor") \
        if isinstance(item.get("source_anchor"), str) else None

    if kind == K_RB:
        for field in ("left", "right", "op"):
            if field not in item:
                return _unparsed(rid, kind, statement, anchor,
                                 "missing field '%s'" % field)
        op_raw = item["op"]
        if not isinstance(op_raw, str) or op_raw not in OPS:
            return _unparsed(rid, kind, statement, anchor,
                             "operator not in the declared table "
                             "(<, <=, =, >, >=, lt, le, eq, gt, ge, ==, "
                             "!=, <>, ne): %r"
                             % (op_raw,))
        lo_a, hi_a, basis_a, err = parse_entry(item["left"])
        if err:
            return _unparsed(rid, kind, statement, anchor, "left: %s" % err)
        lo_b, hi_b, basis_b, err = parse_entry(item["right"])
        if err:
            return _unparsed(rid, kind, statement, anchor, "right: %s" % err)
        verdict, cmp_basis = execute_cmp(lo_a, hi_a, lo_b, hi_b, OPS[op_raw])
        basis = "%s; A: %s%s; B: %s%s" % (
            cmp_basis, basis_a, _denominator_note(item["left"]),
            basis_b, _denominator_note(item["right"]))
        if verdict == V_FAIL:
            basis += _band_recast_hint(item["left"]) \
                + _band_recast_hint(item["right"])
        return {
            "id": rid, "kind": kind, "statement": statement,
            "verdict": verdict,
            "basis": basis,
            "source_anchor": anchor,
        }

    if kind == K_IC:
        if "interval" not in item:
            return _unparsed(rid, kind, statement, anchor,
                             "missing field 'interval'")
        iv = item["interval"]
        if not isinstance(iv, dict) or set(iv) != {"x", "lo", "hi"}:
            return _unparsed(rid, kind, statement, anchor,
                             "interval must be an object with exactly the "
                             "keys x, lo, hi: %r" % (iv,))
        lo_x, hi_x, x_basis, err = parse_entry(iv["x"])
        if err:
            return _unparsed(rid, kind, statement, anchor, "x: %s" % err)
        lo_iv, _, lo_basis, err = parse_entry(iv["lo"])
        if err:
            return _unparsed(rid, kind, statement, anchor, "lo: %s" % err)
        _, hi_iv, hi_basis, err = parse_entry(iv["hi"])
        if err:
            return _unparsed(rid, kind, statement, anchor, "hi: %s" % err)
        if lo_iv > hi_iv:
            return _unparsed(rid, kind, statement, anchor,
                             "inverted interval: lo=%s > hi=%s"
                             % (lo_iv, hi_iv))
        verdict, cmp_basis = execute_contain(lo_x, hi_x, lo_iv, hi_iv)
        return {
            "id": rid, "kind": kind, "statement": statement,
            "verdict": verdict,
            "basis": "%s; x: %s; lo: %s; hi: %s"
                     % (cmp_basis, x_basis, lo_basis, hi_basis),
            "source_anchor": anchor,
        }

    if kind == K_TP:
        target = item.get("target")
        if not isinstance(target, str) or not target.strip():
            return _unparsed(rid, kind, statement, anchor,
                             "target must be a non-empty string: %r"
                             % (target,))
        return {
            "id": rid, "kind": kind, "statement": statement,
            "verdict": V_PLAN,
            "basis": ("plan-only: no approved high-precision transcendental "
                      "backend in stdlib scope; the plan is the deliverable, "
                      "no numeric verdict fabricated"),
            "plan": build_plan(target),
            "source_anchor": anchor,
        }

    if kind == K_GCD:
        # U2-9 (zt118:1 field contract: left,right - the written integer
        # pair and its claimed gcd): the gcd of the WRITTEN p and q is the
        # subject, so the left side must be a p/q fraction string (a
        # normalized Fraction would erase the written pair); the right
        # side must be an exact integer point (no band may claim a gcd).
        for field in ("left", "right"):
            if field not in item:
                return _unparsed(rid, kind, statement, anchor,
                                 "missing field '%s'" % field)
        left_raw = item["left"]
        m = FRAC_RE.match(left_raw.strip()) \
            if isinstance(left_raw, str) else None
        if not m:
            return _unparsed(rid, kind, statement, anchor,
                             "gcd-eq left must be a p/q fraction string "
                             "naming the exact integer pair: %r"
                             % (left_raw,))
        try:
            num = int(m.group(1))
            den = int(m.group(2))
        except ValueError as exc:
            return _unparsed(rid, kind, statement, anchor,
                             "left: %s" % _digit_limit_reason(
                                 exc, m.group(1), m.group(2)))
        if den == 0:
            return _unparsed(rid, kind, statement, anchor,
                             "fraction denominator is zero: '%s'"
                             % left_raw.strip())
        rlo, rhi, r_basis, r_err = parse_entry(item["right"])
        if r_err:
            return _unparsed(rid, kind, statement, anchor,
                             "right: %s" % r_err)
        if rlo != rhi or rlo.denominator != 1:
            return _unparsed(rid, kind, statement, anchor,
                             "gcd-eq right must be an exact integer point "
                             "(a banded decimal cannot claim a gcd): %s"
                             % r_basis)
        g = math.gcd(abs(num), abs(den))
        ok = (g == rlo)
        basis = ("executed gcd(|%s|, |%s|) = %s == %s -> %s"
                 % (m.group(1), m.group(2), g, rlo, str(ok).lower()))
        return {
            "id": rid, "kind": kind, "statement": statement,
            "verdict": (V_PASS if ok else V_FAIL),
            "basis": basis,
            "source_anchor": anchor,
        }

    if kind == K_NI:
        # U2-9 (zt118:1 field contract: single entry): the claim is that
        # the entry's exact written value is not an integer.  The value
        # is recovered exactly from the parsed walls ((lo+hi)/2, exact
        # Fraction arithmetic - the walls of a banded decimal are
        # symmetric around the written value), zero floats.
        if "value" not in item:
            return _unparsed(rid, kind, statement, anchor,
                             "missing field 'value'")
        lo, hi, basis, err = parse_entry(item["value"])
        if err:
            return _unparsed(rid, kind, statement, anchor,
                             "value: %s" % err)
        value = (lo + hi) / 2
        ok = value.denominator != 1
        check_basis = ("executed non-integer check: exact written value "
                       "%s carries denominator %d -> %s"
                       % (value, value.denominator,
                          "non-integer" if ok else "integer"))
        return {
            "id": rid, "kind": kind, "statement": statement,
            "verdict": (V_PASS if ok else V_FAIL),
            "basis": "%s (%s)" % (check_basis, basis),
            "source_anchor": anchor,
        }

    return _unparsed(rid, kind, statement, anchor,
                     "unknown kind %r (expected %s | %s | %s | %s | %s)"
                     % (kind, K_RB, K_IC, K_TP, K_GCD, K_NI))


def probe_body(claims):
    """Probe a parsed claim-file body (any JSON value) into report rows."""
    if not isinstance(claims, list):
        return [_unparsed("(file)", None, None, None,
                          "claim file top level is not a JSON array: %s"
                          % type(claims).__name__)]
    return [probe_row(i, item) for i, item in enumerate(claims)]


SCAN_FACE = {
    "scanned": (
        "the caller-named --claim JSON file: every claim object listed in "
        "file order; entries parsed to exact Fractions (p/q points or "
        "declared-precision decimal bands); rational-bound and "
        "interval-containment verdicts executed by exact rational "
        "comparison (zero floats); gcd-eq executed on the written integer "
        "pair; non-integer executed on the exact written value; "
        "transcendental-plan targets token-"
        "scanned into a bound-discipline verification plan"),
    "not_scanned": (
        "numeric truth beyond the parsed entries: no approved "
        "high-precision transcendental backend exists in stdlib scope, so "
        "kind transcendental-plan is planned (PLANNED) and never judged; "
        "claim provenance and the adequacy of each declared precision are "
        "not audited; a FAIL says the recorded comparison is false as "
        "executed, not that the underlying mathematics is false"),
    "negative_finding": (
        "a FAIL or UNPARSED row is a finding: each red row id is named on "
        "stderr and the exit code is 1; UNPARSED means the claim's numbers "
        "did not parse (an honest row), never a silent skip; PLANNED rows "
        "carry plans and no numeric verdict by design"),
    "equivalents": (
        "a re-run over the same claim file is field-for-field equal "
        "(deterministic exact arithmetic); a same-claims cross-check by "
        "any independent exact-rational comparator must agree row for row; "
        "the --selftest frozen vector group is the offline "
        "behavioral witness"),
}


def run_probe(claim_path):
    """Probe one claim file; returns (report, rc, red_rows).

    rc is 0 iff no FAIL and no UNPARSED row; 1 otherwise, with red_rows
    listing every red row as its (1-based ordinal, id, kind) for the
    stderr red list (U2-10: the ordinal and kind localize a red in a
    multi-row file without re-parsing the report); 2 for an unreadable
    claim path (a usage error).
    """
    try:
        with open(claim_path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        return None, 2, ["claim file unreadable: %s" % exc]
    try:
        claims = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        claims = "unparseable: %s" % exc
    rows = probe_body(claims)
    counts = {
        "total": len(rows),
        "pass": sum(1 for r in rows if r["verdict"] == V_PASS),
        "fail": sum(1 for r in rows if r["verdict"] == V_FAIL),
        "planned": sum(1 for r in rows if r["verdict"] == V_PLAN),
        "unparsed": sum(1 for r in rows if r["verdict"] == V_UNPARSED),
    }
    red_rows = [(i, r["id"], r.get("kind"))
                for i, r in enumerate(rows, 1)
                if r["verdict"] in (V_FAIL, V_UNPARSED)]
    report = {
        "schema": REPORT_SCHEMA,
        "claim_file": {
            "value": claim_path,
            "basis": "the --claim path as given on the command line",
        },
        "claims": {
            "value": rows,
            "basis": "one row per claim object in file order; id, kind, "
                     "statement and source_anchor carried verbatim; the "
                     "row basis records the exact executed comparison",
        },
        "counts": {
            "value": counts,
            "basis": "counting rule: total = claim rows in file order; "
                     "pass/fail/planned/unparsed counted by verdict; "
                     "fail + unparsed > 0 makes rc 1 (fail loud)",
        },
        "scan_face": dict(SCAN_FACE),
    }
    rc = 0 if (counts["fail"] == 0 and counts["unparsed"] == 0) else 1
    return report, rc, red_rows


MISSING_FIELD_RE = re.compile(r"missing field '([^']+)'")


def build_ledger(rows):
    """Render the report rows as a rocqwash-probe-ledger/1 records shell.

    This is the shell the chain_graph face consumes (a records dict keyed
    by name; chain_graph reads the rc, verdict, missing and red fields of
    each record and accumulates its own batches history).  The claim-to-
    record mapping, declared here because the probe is not a compile
    probe:

      rc       0 for a PASS or PLANNED row (nothing red), 1 for a FAIL or
               UNPARSED row (the chain_graph washable = rc==0 shape),
      verdict  the row verdict verbatim (PASS/FAIL/PLANNED/UNPARSED),
      missing  the missing-field name captured from an UNPARSED basis
               (the missing-library slot of a compile-probe record),
               null when the row names no missing field,
      red      the row basis (the executed comparison or the parse
               reason) for a red row, the empty string otherwise (the
               text slot chain_graph runs its missing-library regex over).

    Duplicate row ids cannot share one records key (the shell is a
    dict): the later row takes a numeric suffix in file order (id2,
    id3, ...), the same label-collision rule the chain_graph merge
    applies to batch labels.
    """
    records = {}
    seen = {}
    for row in rows:
        rid = row["id"]
        if rid in records:
            seen[rid] = seen.get(rid, 1) + 1
            rid = "%s%d" % (rid, seen[rid])
        verdict = row["verdict"]
        red_row = verdict in (V_FAIL, V_UNPARSED)
        red_text = row["basis"] if red_row else ""
        m = MISSING_FIELD_RE.search(red_text) if red_row else None
        records[rid] = {
            "rc": 1 if red_row else 0,
            "verdict": verdict,
            "missing": m.group(1) if m else None,
            "red": red_text,
        }
    return {
        "schema": LEDGER_SCHEMA,
        "n_records": len(records),
        "n_pass": sum(1 for r in records.values() if r["verdict"] == V_PASS),
        "n_fail": sum(1 for r in records.values() if r["verdict"] == V_FAIL),
        "n_planned": sum(1 for r in records.values()
                         if r["verdict"] == V_PLAN),
        "n_unparsed": sum(1 for r in records.values()
                          if r["verdict"] == V_UNPARSED),
        "records": records,
    }


def _emit_json(payload):
    """One UTF-8 JSON line on stdout, console-encoder independent."""
    sys.stdout.buffer.write(
        (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


# --------------------------------------------------------------- selftest

def _selftest():
    """Run the frozen 70-vector group in-process; return 0 green or 1 red.

    Zero network, zero subprocess, zero repository writes: the vectors run
    against synthetic claim files in a system temporary directory and
    against the parse/plan/execute functions directly.  The vector count
    is itself a frozen vector: any other count is a red.
    """
    failures = []
    passed = []

    def check(name, cond, detail=""):
        if cond:
            passed.append(name)
            print("[PASS] %s" % name)
        else:
            failures.append("%s: %s" % (name, detail or "vector red"))

    tmp = tempfile.mkdtemp(prefix="numeric_probe_selftest_")
    try:
        def write_claims(name, doc):
            path = os.path.join(tmp, name)
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                if isinstance(doc, str):
                    handle.write(doc)
                else:
                    json.dump(doc, handle)
            return path

        # ---- group P: entry parse faces (9 vectors) --------------------
        lo, hi, basis, err = parse_entry("3/4")
        check("P1 fraction-point",
              err is None and lo == Fraction(3, 4) and hi == Fraction(3, 4)
              and basis == "exact rational point 3/4 (entry '3/4')")
        lo, hi, _, err = parse_entry("-2/5")
        check("P2 fraction-negative",
              err is None and lo == Fraction(-2, 5) and hi == lo)
        _, _, _, err = parse_entry("3/0")
        check("P3 fraction-zero-denominator",
              err is not None and "denominator is zero" in err)
        lo, hi, _, err = parse_entry("3.14")
        check("P4 decimal-band",
              err is None and lo == Fraction(627, 200)
              and hi == Fraction(629, 200))
        lo, hi, _, err = parse_entry("42")
        check("P5 bare-integer-point",
              err is None and lo == Fraction(42) and hi == lo)
        lo, hi, _, err = parse_entry({"value": "3.14", "precision": 4})
        check("P6 declared-precision-band",
              err is None and lo == Fraction(62799, 20000)
              and hi == Fraction(62801, 20000))
        _, _, _, err = parse_entry("1e-3")
        check("P7 exponent-form-rejected", err is not None)
        _, _, _, err = parse_entry("abc")
        check("P8 garbage-rejected", err is not None)
        _, _, _, err = parse_entry(42)
        check("P9 non-string-entry-rejected", err is not None)

        # ---- group R: executed rational-bound faces (8 vectors) --------
        path = write_claims("rb1.json", [
            {"id": "rb1", "kind": K_RB, "statement": "1/3 < 1/2",
             "left": "1/3", "op": "<", "right": "1/2", "source_anchor": "s1"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("R1 lt-pass", rc == 0 and red == []
              and row["verdict"] == V_PASS)
        check("R2 comparison-recorded",
              row["basis"] == "executed hi(A)=1/3 < lo(B)=1/2 -> true; "
              "A: exact rational point 1/3 (entry '1/3'); "
              "B: exact rational point 1/2 (entry '1/2')")
        path = write_claims("rb2.json", [
            {"id": "rb2", "kind": K_RB, "left": "0.7", "op": "<",
             "right": "2/3"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("R3 lt-fail-decimal-band",
              rc == 1 and [r[1] for r in red] == ["rb2"] and row["verdict"] == V_FAIL
              and "executed hi(A)=3/4 < lo(B)=2/3 -> false" in row["basis"])
        path = write_claims("rb3.json", [
            {"id": "rb3", "kind": K_RB, "left": "3.14", "op": "<",
             "right": "22/7"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("R4 lt-band-touch-fail",
              row["verdict"] == V_FAIL
              and "executed hi(A)=629/200 < lo(B)=22/7 -> false"
              in row["basis"])
        path = write_claims("rb45.json", [
            {"id": "rb4", "kind": K_RB, "left": "6/8", "op": "<=",
             "right": "3/4"},
            {"id": "rb5", "kind": K_RB, "left": "1/2", "op": "le",
             "right": "1/3"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("R5 le-pass-and-fail",
              rows[0]["verdict"] == V_PASS and rows[1]["verdict"] == V_FAIL
              and [r[1] for r in red] == ["rb5"])
        path = write_claims("rb67.json", [
            {"id": "rb6", "kind": K_RB, "left": "3/4", "op": "=",
             "right": "6/8"},
            {"id": "rb7", "kind": K_RB, "left": "3.14", "op": "=",
             "right": "3.14"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("R6 eq-pass-points",
              rows[0]["verdict"] == V_PASS
              and "executed exact-point equality A=[3/4, 3/4] "
                  "B=[3/4, 3/4] -> true" in rows[0]["basis"])
        check("R7 eq-fail-bands",
              rows[1]["verdict"] == V_FAIL
              and "executed exact-point equality A=[627/200, 629/200] "
                  "B=[627/200, 629/200] -> false" in rows[1]["basis"])
        path = write_claims("rb8.json", [
            # (UPG-9: "<>" joined the table as an ne spelling, so the
            # unknown-op vector moved to a spelling still outside it)
            {"id": "rb8", "kind": K_RB, "left": "1", "op": "=<",
             "right": "0"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("R8 unknown-op-unparsed",
              row["verdict"] == V_UNPARSED
              and "operator not in the declared table" in row["basis"])
        path = write_claims("rb9.json", [
            {"id": "rb9", "kind": K_RB, "left": "1/2", "op": ">",
             "right": "1/3"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("R9 gt-pass", rc == 0 and red == []
              and row["verdict"] == V_PASS
              and "executed lo(A)=1/2 > hi(B)=1/3 -> true" in row["basis"])
        path = write_claims("rb1011.json", [
            {"id": "rb10", "kind": K_RB, "left": "1/2", "op": ">",
             "right": "1/2"},
            {"id": "rb11", "kind": K_RB, "left": "0.7", "op": ">",
             "right": "2/3"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("R10 gt-fail-touch-and-band",
              rc == 1 and [r[1] for r in red] == ["rb10", "rb11"]
              and rows[0]["verdict"] == V_FAIL
              and "executed lo(A)=1/2 > hi(B)=1/2 -> false"
                  in rows[0]["basis"]
              and rows[1]["verdict"] == V_FAIL
              and "executed lo(A)=13/20 > hi(B)=2/3 -> false"
                  in rows[1]["basis"])
        path = write_claims("rb1213.json", [
            {"id": "rb12", "kind": K_RB, "left": "1/2", "op": ">=",
             "right": "1/2"},
            {"id": "rb13", "kind": K_RB, "left": "1/3", "op": ">=",
             "right": "1/2"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("R11 ge-pass-and-fail",
              rc == 1 and [r[1] for r in red] == ["rb13"]
              and rows[0]["verdict"] == V_PASS
              and "executed lo(A)=1/2 >= hi(B)=1/2 -> true"
                  in rows[0]["basis"]
              and rows[1]["verdict"] == V_FAIL
              and "executed lo(A)=1/3 >= hi(B)=1/2 -> false"
                  in rows[1]["basis"])
        path = write_claims("rb1415.json", [
            {"id": "rb14", "kind": K_RB, "left": "2", "op": "gt",
             "right": "1"},
            {"id": "rb15", "kind": K_RB, "left": "1", "op": "ge",
             "right": "1"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("R12 gt-ge-word-aliases",
              rc == 0 and rows[0]["verdict"] == V_PASS
              and rows[1]["verdict"] == V_PASS
              and "executed lo(A)=2 > hi(B)=1 -> true" in rows[0]["basis"]
              and "executed lo(A)=1 >= hi(B)=1 -> true" in rows[1]["basis"])

        # ---- group I: interval-containment faces (6 vectors) ------------
        path = write_claims("iv.json", [
            {"id": "iv1", "kind": K_IC, "interval": {"x": "1/2",
                                                     "lo": "0", "hi": "1"}},
            {"id": "iv2", "kind": K_IC,
             "interval": {"x": {"value": "0.5", "precision": 2},
                          "lo": "0.49", "hi": "0.51"}},
            {"id": "iv3", "kind": K_IC,
             "interval": {"x": {"value": "0.5", "precision": 2},
                          "lo": "1/2", "hi": "1"}},
            {"id": "iv4", "kind": K_IC, "interval": {"x": "1", "lo": "0",
                                                     "hi": "1"}},
            {"id": "iv5", "kind": K_IC, "interval": {"x": "-1/2", "lo": "0",
                                                     "hi": "1"}}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("I1 point-inside-pass",
              rows[0]["verdict"] == V_PASS
              and "executed 0 <= 1/2 and 1/2 <= 1 -> true" in rows[0]["basis"]
              and rc == 1 and [r[1] for r in red] == ["iv3", "iv5"])
        check("I2 banded-x-inside-pass",
              rows[1]["verdict"] == V_PASS
              and "executed 97/200 <= 99/200 and 101/200 <= 103/200 -> true"
              in rows[1]["basis"])
        check("I3 banded-x-pokes-below-fail",
              rows[2]["verdict"] == V_FAIL
              and "executed 1/2 <= 99/200" in rows[2]["basis"])
        check("I4 closed-endpoint-touch-pass",
              rows[3]["verdict"] == V_PASS
              and "executed 0 <= 1 and 1 <= 1 -> true" in rows[3]["basis"])
        check("I5 below-fail", rows[4]["verdict"] == V_FAIL)
        path = write_claims("iv6.json", [
            {"id": "iv6", "kind": K_IC, "interval": {"x": "1/2", "lo": "1",
                                                     "hi": "0"}}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("I6 inverted-interval-unparsed",
              row["verdict"] == V_UNPARSED
              and "inverted interval: lo=1 > hi=0" in row["basis"])

        # ---- group T: transcendental-plan faces (5 vectors) -------------
        path = write_claims("tp1.json", [
            {"id": "tp1", "kind": K_TP, "statement": "ln(65)/4 - 27/26 > 0",
             "target": "ln(65)/4 vs 27/26, with zeta(s) and psi(182) walls",
             "source_anchor": "prop3.1"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("T1 planned-verdict",
              row["verdict"] == V_PLAN and rc == 0 and red == [])
        check("T2 plan-shape",
              set(row["plan"]) == {"compute", "bound_discipline",
                                   "symbols_detected", "artifacts",
                                   "out_of_scope"})
        check("T3 symbol-detection-zeta-psi-ln",
              row["plan"]["symbols_detected"] == ["zeta", "psi", "ln"]
              and all(s["step"] for s in row["plan"]["bound_discipline"]))
        path = write_claims("tp2.json", [
            {"id": "tp2", "kind": K_TP,
             "target": "theta(17) < pi - 3.14 and gamma < 1/2"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("T4 symbol-detection-theta-pi-gamma",
              row["plan"]["symbols_detected"] == ["theta", "pi", "euler_gamma"])
        check("T5 no-numeric-verdict",
              row["verdict"] not in (V_PASS, V_FAIL)
              and "no numeric verdict fabricated" in row["basis"])

        # ---- group U: UNPARSED honest-row faces (6 vectors) -------------
        path = write_claims("un.json", [
            {"id": "u1", "kind": K_RB, "left": "1/2", "op": "<"},
            {"id": "u2", "kind": K_RB, "left": "1/2", "right": "1/3"},
            {"id": "u3", "kind": K_IC, "interval": {"lo": "0", "hi": "1"}},
            {"id": "u4", "kind": "float-compare", "left": "1/2", "op": "<",
             "right": "1/3"},
            {"id": "u5", "kind": K_RB, "left": "2/-", "op": "<",
             "right": "1"},
            "not an object"])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("U1 missing-right-unparsed",
              rows[0]["verdict"] == V_UNPARSED
              and "missing field 'right'" in rows[0]["basis"])
        check("U2 missing-op-unparsed",
              rows[1]["verdict"] == V_UNPARSED
              and "missing field 'op'" in rows[1]["basis"])
        check("U3 interval-missing-key-unparsed",
              rows[2]["verdict"] == V_UNPARSED
              and "exactly the keys x, lo, hi" in rows[2]["basis"])
        check("U4 unknown-kind-unparsed",
              rows[3]["verdict"] == V_UNPARSED
              and "unknown kind 'float-compare'" in rows[3]["basis"])
        check("U5 bad-entry-unparsed",
              rows[4]["verdict"] == V_UNPARSED
              and "left: entry is neither" in rows[4]["basis"])
        check("U6 non-object-row-unparsed",
              rows[5]["verdict"] == V_UNPARSED
              and rows[5]["id"] == "(row 6)"
              and "not a JSON object" in rows[5]["basis"])

        # ---- group S: report shape faces (5 vectors) --------------------
        path = write_claims("shape.json", [
            {"id": "g1", "kind": K_RB, "left": "1/3", "op": "<=",
             "right": "1/2"},
            {"id": "g2", "kind": K_TP, "target": "zeta(-1) wall"}])
        report, rc, red = run_probe(path)
        check("S1 counts-wrap",
              set(report["counts"]) == {"value", "basis"}
              and set(report["counts"]["value"])
              == {"total", "pass", "fail", "planned", "unparsed"}
              and report["counts"]["value"] == {"total": 2, "pass": 1,
                                                "fail": 0, "planned": 1,
                                                "unparsed": 0})
        check("S2 claim-file-and-claims-wrap",
              set(report["claim_file"]) == {"value", "basis"}
              and set(report["claims"]) == {"value", "basis"}
              and all(set(r) >= {"id", "kind", "verdict", "basis"}
                      for r in report["claims"]["value"]))
        check("S3 scan-face-four-fields",
              set(report["scan_face"]) == {"scanned", "not_scanned",
                                           "negative_finding", "equivalents"})
        check("S4 verdict-domain",
              all(r["verdict"] in (V_PASS, V_FAIL, V_PLAN, V_UNPARSED)
                  for r in report["claims"]["value"]))
        path = write_claims("notarray.json", {"id": "x", "kind": "n/a"})
        report, rc, red = run_probe(path)
        check("S5 non-array-file-one-unparsed-row",
              rc == 1 and report["counts"]["value"]["total"] == 1
              and report["claims"]["value"][0]["id"] == "(file)"
              and "not a JSON array" in report["claims"]["value"][0]["basis"])

        # ---- group E: rc faces (3 vectors) ------------------------------
        path = write_claims("green.json", [
            {"id": "e1", "kind": K_RB, "left": "1/3", "op": "<",
             "right": "1/2"},
            {"id": "e2", "kind": K_TP, "target": "psi(182) wall"}])
        report, rc, red = run_probe(path)
        check("E1 rc-green", rc == 0 and red == [])
        path = write_claims("mixed.json", [
            {"id": "e3", "kind": K_RB, "left": "1/2", "op": "<",
             "right": "1/3"},
            {"id": "e4", "kind": K_RB, "left": "3/0", "op": "<",
             "right": "1"}])
        report, rc, red = run_probe(path)
        check("E2 rc-red-lists-ids", rc == 1 and [r[1] for r in red] == ["e3", "e4"])
        check("E3 usage-faces",
              main(["--claim", os.path.join(tmp, "missing.json")]) == 2
              and main(["--selftest", "--claim", path]) == 2)

        # ---- group L: --ledger-out faces (7 vectors) --------------------
        path = write_claims("lmix.json", [
            {"id": "l1", "kind": K_RB, "left": "1/2", "op": ">",
             "right": "1/3"},
            {"id": "l2", "kind": K_RB, "left": "1/3", "op": ">",
             "right": "1/2"},
            {"id": "l3", "kind": K_TP, "target": "psi(182) wall"},
            {"id": "l4", "kind": K_RB, "left": "1/2", "op": "<"}])
        report, rc, red = run_probe(path)
        ledger = build_ledger(report["claims"]["value"])
        check("L1 ledger-shell-shape",
              ledger["schema"] == LEDGER_SCHEMA
              and set(ledger) == {"schema", "n_records", "n_pass", "n_fail",
                                  "n_planned", "n_unparsed", "records"}
              and set(ledger["records"]) == {"l1", "l2", "l3", "l4"}
              and ledger["n_records"] == 4
              and (ledger["n_pass"], ledger["n_fail"], ledger["n_planned"],
                   ledger["n_unparsed"]) == (1, 1, 1, 1))
        fail_basis = report["claims"]["value"][1]["basis"]
        check("L2 ledger-record-fields",
              set(ledger["records"]["l1"]) == {"rc", "verdict", "missing",
                                               "red"}
              and ledger["records"]["l1"] == {"rc": 0, "verdict": V_PASS,
                                              "missing": None, "red": ""}
              and ledger["records"]["l2"]["rc"] == 1
              and ledger["records"]["l2"]["verdict"] == V_FAIL
              and ledger["records"]["l2"]["red"] == fail_basis
              and ledger["records"]["l2"]["missing"] is None
              and ledger["records"]["l3"] == {"rc": 0, "verdict": V_PLAN,
                                              "missing": None, "red": ""})
        check("L3 ledger-missing-field-capture",
              ledger["records"]["l4"]["rc"] == 1
              and ledger["records"]["l4"]["verdict"] == V_UNPARSED
              and ledger["records"]["l4"]["missing"] == "right"
              and "missing field 'right'" in ledger["records"]["l4"]["red"])
        ledger_path = os.path.join(tmp, "ledger.json")
        rc_main = main(["--claim", path, "--ledger-out", ledger_path])
        with open(ledger_path, "rb") as handle:
            written = json.loads(handle.read().decode("utf-8"))
        check("L4 ledger-file-written-alongside-report",
              rc_main == 1 and written == ledger
              and written["schema"] == LEDGER_SCHEMA
              and written["records"]["l2"]["rc"] == 1)
        path = write_claims("ldup.json", [
            {"id": "dup", "kind": K_RB, "left": "1/2", "op": ">",
             "right": "1/3"},
            {"id": "dup", "kind": K_RB, "left": "1", "op": ">",
             "right": "0"}])
        report, rc, red = run_probe(path)
        ledger = build_ledger(report["claims"]["value"])
        check("L5 ledger-duplicate-id-suffix",
              set(ledger["records"]) == {"dup", "dup2"}
              and ledger["n_records"] == 2
              and ledger["records"]["dup"]["verdict"] == V_PASS
              and ledger["records"]["dup2"]["verdict"] == V_PASS)
        check("L6 ledger-usage-conflict",
              main(["--selftest", "--ledger-out",
                    os.path.join(tmp, "x.json")]) == 2)
        captured = io.StringIO()
        old_err = sys.stderr
        sys.stderr = captured
        try:
            rc7 = main(["--claim", path, "--ledger-out",
                        os.path.join(tmp, "no_dir", "l.json")])
        finally:
            sys.stderr = old_err
        check("L7 ledger-write-fail-loud",
              rc7 == 1 and "--ledger-out write failed" in captured.getvalue())

        # ---- group N: ne operator, denominator echo, mis-shape lock,
        # band-recast hint (UPG-9 + UPG-11, PRM-FBUP-20261220, 4 vectors) --
        path = write_claims("ne.json", [
            {"id": "n1", "kind": K_RB, "left": "1/3", "op": "!=",
             "right": "1/2"},
            {"id": "n2", "kind": K_RB, "left": "1/2", "op": "ne",
             "right": "1/2"},
            {"id": "n3", "kind": K_RB, "left": "2/3", "op": "<>",
             "right": "1/2"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("N1 ne-disjunction-pass-touch-fail-alias",
              rc == 1 and [r[1] for r in red] == ["n2"]
              and rows[0]["verdict"] == V_PASS
              and "executed disjoint-band inequality hi(A)=1/3 < lo(B)=1/2 "
                  "or lo(A)=1/3 > hi(B)=1/2 -> true" in rows[0]["basis"]
              and rows[1]["verdict"] == V_FAIL
              and "or lo(A)=1/2 > hi(B)=1/2 -> false" in rows[1]["basis"]
              and rows[2]["verdict"] == V_PASS
              and "executed disjoint-band inequality" in rows[2]["basis"])
        path = write_claims("echo.json", [
            {"id": "n4", "kind": K_RB, "left": "1/1000", "op": "<",
             "right": "1/2"},
            {"id": "n5", "kind": K_RB, "left": "0.7", "op": "<",
             "right": "2/3"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("N2 echo-and-band-hint-fail-only",
              rows[0]["verdict"] == V_PASS
              and "(denominator 10^3, exponent 3)" in rows[0]["basis"]
              and "recast hint" not in rows[0]["basis"]
              and rows[1]["verdict"] == V_FAIL
              and "(denominator 10^1, exponent 1)" in rows[1]["basis"]
              and "recast hint: the decimal-spelled bound carried the "
                  "+/- 10^-1/2 band" in rows[1]["basis"])
        canon = write_claims("canon.json", [
            {"id": "c1", "kind": K_RB, "left": "1/3", "op": "<",
             "right": "1/2"},
            {"id": "c2", "kind": K_RB, "left": "2/3", "op": ">",
             "right": "1/2"}])
        report, rc, red = run_probe(canon)
        check("N3 mis-shape-prevalidation-lock",
              rc == 0 and red == []
              and [r["verdict"] for r in report["claims"]["value"]]
              == [V_PASS, V_PASS])
        misshaped = write_claims("misshape.json", [
            {"id": "n6", "kind": K_RB, "left": [1, 2], "op": "<",
             "right": "1"}])
        report, rc, red = run_probe(misshaped)
        row = report["claims"]["value"][0]
        check("N4 array-form-entry-instant-unparsed",
              rc == 1 and [r[1] for r in red] == ["n6"]
              and row["verdict"] == V_UNPARSED
              and "entry is neither a string nor a {value, precision} "
                  "object" in row["basis"])

        # ---- group D8: digit-limit typed guard (U2-8, 3 vectors) -------
        big = "9" * 5000
        path = write_claims("bigfrac.json", [
            {"id": "d8a", "kind": K_RB, "left": "%s/7" % big, "op": "<",
             "right": "1"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("D8a p-q-digit-limit-typed-unparsed",
              rc == 1 and [r[1] for r in red] == ["d8a"]
              and row["verdict"] == V_UNPARSED
              and "digit limit" in row["basis"]
              and "int_max_str_digits" in row["basis"]
              and "5000 digit(s)" in row["basis"]
              and "1 digit(s)" in row["basis"])
        path = write_claims("bigdec.json", [
            {"id": "d8b", "kind": K_RB, "left": big + ".5", "op": "<",
             "right": "1"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("D8b decimal-digit-limit-typed-unparsed",
              rc == 1 and [r[1] for r in red] == ["d8b"]
              and row["verdict"] == V_UNPARSED
              and "digit limit" in row["basis"]
              and "left: " in row["basis"])
        path = write_claims("smallctl.json", [
            {"id": "d8c", "kind": K_RB, "left": "123/7", "op": "<",
             "right": "18"}])
        report, rc, red = run_probe(path)
        row = report["claims"]["value"][0]
        check("D8c small-literal-control-unchanged",
              rc == 0 and red == [] and row["verdict"] == V_PASS
              and "exact rational point" in row["basis"])

        # ---- group K2: gcd-eq / non-integer kinds (U2-9, 7 vectors) ----
        path = write_claims("kinds.json", [
            {"id": "k1", "kind": K_GCD, "left": "6/8", "right": "2"},
            {"id": "k2", "kind": K_GCD, "left": "6/8", "right": "1"},
            {"id": "k3", "kind": K_GCD, "left": "0.5", "right": "1"},
            {"id": "k4", "kind": K_GCD, "left": "6/8", "right": "0.5"},
            {"id": "k5", "kind": K_NI, "value": "22/7"},
            {"id": "k6", "kind": K_NI, "value": "4/2"},
            {"id": "k7", "kind": "no-such-kind"}])
        report, rc, red = run_probe(path)
        rows = report["claims"]["value"]
        check("K2a gcd-pass-on-written-pair",
              rows[0]["verdict"] == V_PASS
              and "executed gcd(|6|, |8|) = 2 == 2 -> true" in rows[0]["basis"])
        check("K2b gcd-fail-named-exactly",
              rows[1]["verdict"] == V_FAIL
              and "executed gcd(|6|, |8|) = 2 == 1 -> false" in rows[1]["basis"])
        check("K2c gcd-left-decimal-unparsed",
              rows[2]["verdict"] == V_UNPARSED
              and "p/q fraction string" in rows[2]["basis"])
        check("K2d gcd-right-band-unparsed",
              rows[3]["verdict"] == V_UNPARSED
              and "exact integer point" in rows[3]["basis"]
              and "banded decimal cannot claim a gcd" in rows[3]["basis"])
        check("K2e non-integer-pass",
              rows[4]["verdict"] == V_PASS
              and "22/7 carries denominator 7 -> non-integer"
              in rows[4]["basis"])
        check("K2f non-integer-fail-on-integer",
              rows[5]["verdict"] == V_FAIL
              and "carries denominator 1 -> integer" in rows[5]["basis"])
        check("K2g unknown-kind-names-new-vocabulary",
              rows[6]["verdict"] == V_UNPARSED
              and "gcd-eq" in rows[6]["basis"]
              and "non-integer" in rows[6]["basis"])

        # ---- group S9: rc1 stderr localization + face line (U2-10 +
        # ceil idiom description, 3 vectors) ----
        path = write_claims("s9red.json", [
            {"id": "s9-ok", "kind": K_RB, "left": "1/3", "op": "<",
             "right": "1/2"},
            {"id": "s9-bad", "kind": K_RB, "left": "1/2", "op": "<",
             "right": "1/3"}])
        sink9 = io.StringIO()   # one shared sink: true write order

        class _TextSink9:
            def write(self, text):
                return sink9.write(text)

        class _ByteSink9:
            def write(self, data):
                return sink9.write(data.decode("utf-8"))

            def flush(self):
                pass

        cap9 = _TextSink9()
        cap9.buffer = _ByteSink9()
        old_out9, old_err9 = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = cap9
        try:
            rc9 = main(["--claim", path])
        finally:
            sys.stdout, sys.stderr = old_out9, old_err9
        both9 = sink9.getvalue()
        check("S9a red-line-ordinal-id-kind-before-report",
              rc9 == 1 and "red row 2/2: id=s9-bad kind=rational-bound"
              in both9
              and both9.index("red row 2/2")
              < both9.index('"schema"'))
        path = write_claims("s9red2.json", [
            {"id": "s9-x", "kind": K_RB, "left": "1/2", "op": "<",
             "right": "1/3"},
            {"id": "s9-y", "kind": K_IC, "interval": {"x": "0.5", "lo": "0",
                                                      "hi": "1/5"}},
            {"id": "s9-z", "kind": K_NI, "value": "4/2"}])
        captured = io.StringIO()
        sys.stderr = captured
        try:
            rc9b = main(["--claim", path])
        finally:
            sys.stderr = old_err9
        err9b = captured.getvalue()
        check("S9b both-reds-named-with-kinds",
              rc9b == 1
              and "red row 1/3: id=s9-x kind=rational-bound" in err9b
              and "red row 2/3: id=s9-y kind=interval-containment" in err9b
              and "red row 3/3: id=s9-z kind=non-integer" in err9b)
        check("S9c ceil-idiom-line-on-face-doc",
              "N = ceil(x) casts as the two-row pair (N-1 < x, x < N)"
              in (__doc__ or ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Frozen vector-count envelope: the group above must hold exactly 57.
    if len(passed) + len(failures) != SELFTEST_VECTOR_COUNT:
        failures.append("vector-count-freeze: %d vectors ran, the frozen "
                        "vector is %d"
                        % (len(passed) + len(failures),
                           SELFTEST_VECTOR_COUNT))
    if failures:
        for line in failures:
            sys.stderr.write("NUMERIC-PROBE-SELFTEST FAIL %s\n" % line)
        return 1
    print("[SELFTEST] %s green: %d vector(s), 0 fail"
          % (TOOL, SELFTEST_VECTOR_COUNT))
    return 0


def main(argv=None):
    """Flag gate, then the selected face: --selftest, or the --claim probe."""
    parser = argparse.ArgumentParser(
        prog="numeric_probe.py",
        description="exact-arithmetic re-verification gate for claimed "
                    "numerical verifications (Fraction only, zero floats, "
                    "zero subprocess, zero network). Claim kinds and their "
                    "fields: rational-bound (left/right/op, operator table "
                    "<, <=, =, >, >= with word aliases lt, le, eq, gt, ge, "
                    "==); interval-containment (interval, an object with "
                    "exactly the keys x/lo/hi); transcendental-plan "
                    "(target) emits a plan and returns PLANNED; gcd-eq "
                    "(left as a p/q fraction string naming the exact "
                    "written integer pair, right as the claimed gcd as an "
                    "exact integer point); non-integer (value, one entry). "
                    "Ceil/floor bracket idiom: N = ceil(x) casts as the "
                    "two-row pair (N-1 < x, x < N).")
    parser.add_argument("--claim", default=None,
                        help="claim file: a JSON array of claim objects "
                             "(id, kind, statement, source_anchor, plus "
                             "the kind's field: left/right/op for "
                             "rational-bound, interval for interval-"
                             "containment, target for transcendental-plan)")
    parser.add_argument("--out", default=None,
                        help="additionally write the JSON report to this "
                             "caller-named path")
    parser.add_argument("--ledger-out", default=None,
                        help="additionally write the report rows as a "
                             "rocqwash-probe-ledger/1 records shell (the "
                             "chain_graph records shape) to this "
                             "caller-named path")
    parser.add_argument("--selftest", action="store_true",
                        help="run the frozen vector group in-process and "
                             "exit; takes no other flag")
    args = parser.parse_args(argv)

    if args.selftest:
        if args.claim or args.out or args.ledger_out:
            sys.stderr.write(
                "%s: usage error: --selftest takes no other flag\n" % TOOL)
            return 2
        return _selftest()

    if not args.claim:
        parser.print_usage(sys.stderr)
        sys.stderr.write(
            "%s: usage error: --claim CLAIMS.json is required "
            "(or --selftest)\n" % TOOL)
        return 2

    report, rc, red_rows = run_probe(args.claim)
    if rc == 2:
        sys.stderr.write("%s: %s\n" % (TOOL, red_rows[0]))
        return 2
    if rc == 1:
        # U2-10: the red localization lands BEFORE the full report dump,
        # so a multi-row caller reads ordinal+id+kind straight from
        # stderr and the claim rows stop burying the verdicts under the
        # input echo.
        total = report["counts"]["value"]["total"]
        for ordinal, rid, rkind in red_rows:
            sys.stderr.write("%s: red row %d/%d: id=%s kind=%s\n"
                             % (TOOL, ordinal, total, rid, rkind))
    _emit_json(report)
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(report, handle, ensure_ascii=False, indent=1)
                handle.write("\n")
        except OSError as exc:
            sys.stderr.write("%s: --out write failed: %s\n" % (TOOL, exc))
            return 1
    if args.ledger_out:
        try:
            with open(args.ledger_out, "w", encoding="utf-8",
                      newline="\n") as handle:
                json.dump(build_ledger(report["claims"]["value"]), handle,
                          ensure_ascii=False, indent=1)
                handle.write("\n")
        except OSError as exc:
            sys.stderr.write("%s: --ledger-out write failed: %s\n"
                             % (TOOL, exc))
            return 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
