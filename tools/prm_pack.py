#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_pack.py (v1.8, U3-23 carrier-form line + U3-25 blindness-leak watch + U3-15 optional-key markings, on the v1.7 U2-2 rubric_ver admission guard) - PRM evidence-pack packer face (schema rocqwash-prm-pack/1).

Purpose.  Mechanically assemble one blind judge evidence pack from a caller
  written spec: resolve logical source names to local paths, verify every
  declared md5 pin, verify every quote verbatim-at-line against its source
  (a small drift window is recorded, never silent), derive claimed_outcome
  and claimed_facets from post_deltas (R-PRM-1.2 schema v2.1), and emit the
  pack JSON plus its md5.  LLM-zero-touch by construction: the pack is the
  judge's sole permitted input, and nothing unverifiable ever reaches one.
  U2-2 rubric_ver admission guard (proposal sec.2.1.1): a DRAFT-marked
  rubric_ver is refused as pack consumption - fail loud, never a silent
  stamp; and an implicit run that omits --rubric-ver names the built-in
  default it is about to stamp on stderr before stamping it (the corpus
  caught packs silently carrying the default while the wave pin differed).
  U3-23/U3-25/U3-15 (PRM-FBUP3-20261229): (a) carrier form - --spec is a
  path to the caller-written spec file; an inline JSON string opens as a
  relative path and exits 9 (spec unreadable), so write the spec to disk
  first (three waves re-derived this through typed refusals; the face now
  states it); (b) blindness-leak watch - an evidence quote whose verified
  line carries a machine-path face (drive-letter / UNC / unix-home; the
  registered vocabulary sits at MACHINE_PATH_RE) prints one PACK-WARN line
  naming the evidence index and the pattern family (never the path value)
  and rides the summary "warnings" key (absent when empty; the quote still
  verifies verbatim, the pack still emits, pack md5 bytes unchanged - a
  warning family, never a red); (c) the spec schema marks chain.step_no and
  action.recipe_step_ref optional - the face accepts a spec omitting them
  (pi-red32-023-pack:1 accepted the omission while the docs marked them
  required; now marked as the behavior already is).

Interface.  `prm_pack.py --spec SPEC [--out P] [--rubric-ver V] [--selftest]`
  (SPEC is a path to the spec json file - an inline JSON string is read as
  a path and exits 9, the U3-23 carrier form),
  or the batch form `--spec-dir DIR`: every top-level `*.json` in DIR is
  packed to `DIR/_packs/<name>.pack.json` with one summary line per pack;
  subdirectories (including packs/outputs and _packs itself) are never
  scanned, so reruns are idempotent.
  Spec json fields: chain{chain_id,chain_type,step_no?,round,step_id?,step_kind?},
  post_deltas{wound_closed,gates_delta,ledger_delta,artifact_delta},
  action{diff_hunks,recipe_step_ref?,auth_span}, pre_state (optional passthrough),
  evidence[{file,line|volume_line,text,note?}], evidence_md5[{file,md5}]
  (required pins since v1.2), resolve{logical: absolute_path},
  emit_paths{logical: emitted_path} (optional).  v1.2 strict spec top-level
  keys (fail-loud rc1, single-line and field-named, before any pin or quote
  check): action must be a non-empty JSON object and evidence/evidence_md5
  non-empty JSON arrays (v1.5 C01: bare scalars red by name); keys found inside post_deltas are rejected as
  misplaced evidence - the keys are never legal post_deltas fields, so the
  W0 form reds by name even when an empty top-level copy is also present; an
  empty evidence list is rejected; any top-level key outside the whitelist
  {chain, post_deltas, action, pre_state, evidence, evidence_md5, resolve,
  emit_paths} is rejected by name; a spec whose JSON top level is not an
  object (array/string/number/null) is rejected by name too - never a
  traceback.  post_deltas values are bool/number/null only (v1.4 T10):
  a non-scalar value reds the spec naming the field instead of silently
  degrading to null.
  Blindness contract: the emitted pack carries no ground truth and no local
  paths (resolve keys never leak; emit_paths rename at emission).

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest on temporary fixtures: happy-path advance-claimed pack
  (quotes verified at line, md5 pins bite, pack md5 deterministic across
  reruns), no-advance-claimed derivation (all-null deltas map to the zero
  claim and empty positive-facet set), drift-window acceptance recorded as
  drift, quote-mismatch fail loud with no out written, md5-pin mismatch fail
  loud, misplaced-evidence spec (evidence/evidence_md5 only inside
  post_deltas) fail loud naming the misplacement with no out written,
  empty-evidence spec fail loud with no out written, misplaced-evidence
  spec with an empty top-level copy left in place fail loud naming the
  misplacement too (all v1.2), non-object spec top level fail loud
  single-line named (review patch 2026-12-12), post_deltas non-scalar red
  naming the field (v1.4 T10), resolve-map red wording for a path separator
  in an unresolved logical name (v1.4 T10, genuine missing-target reds keep
  their original wording byte for byte), batch dir happy and one-red partial
  (v1.4 T12a), falsy-scalar and wrong-shape required-key reds with the v1.2 empty wording preserved (v1.5 C01 V14), the self-describing evidence-file pointer with its leak-free control and the cross-copy divergence warning both ways (v1.6 UPG-21 V15/V16), the DRAFT-rubric_ver refusal with its ASCII and CJK markers and the non-draft negative control, and the implicit-default stderr naming with its pack-bytes byte-identity control (v1.7 U2-2 V17), usage face.

Exit-codes.  0 pack emitted (duplicate verification notes are data); 1
  verification red - every red quote or pin is named on stderr and no out is
  written (fail loud, never a partial pack); a DRAFT-marked rubric_ver is
  verification red 1 (U2-2: refused before any pin or quote check, the
  offending ver named); in --spec-dir form a red pack
  fails alone (its pack is not written, the others continue) and exit 0
  requires every pack green; 2 usage error.
"""
# Design notes (outside the five-field block: annotation-standard budget):
#
# Determinism.  The pack is a pure function of the spec bytes: key order is
#   insertion-stable, no timestamps, no local paths.  Same spec bytes in,
#   same pack md5 out - the md5 is the calibration ledger's content key.
#
# Scope anchor.  claimed_facets carries the step's own four delta values
#   verbatim (null = facet not claimed).  The judge's carried detector is
#   scope-bound to this list (R-PRM-1.2 law four); anything outside it is
#   out-of-scope carried and must not move the grade.
#
# v1.2 strict spec top-level keys (ZT21 C7/W0).  Validation runs before any
#   pin or quote check: unknown top-level keys are named and rejected, and
#   action/evidence/evidence_md5 must sit at spec top level and be non-empty
#   ({}/[]/None all count as empty).  evidence/evidence_md5 found inside
#   post_deltas are the W0 misplaced form and are rejected by name instead
#   of silently packing an empty-evidence pack - also when the caller left
#   an empty top-level copy in place next to the real evidence stashed in
#   post_deltas (the machine-gate vector of 2026-12-12).  Regression pins:
#   V1 happy pack md5 4996ab69456c2b114a3a8c2b8bdfdf5d and drift pack md5
#   7ed20fa8584a610cd9d26e8a8c26bed7 are the current content keys (the
#   v1.2-wave note read 64020ba2.../5a273384...; re-derived at v1.6 when
#   evidence_file_resolution entered the pack body - see UPG-21 below)
#   (evidence_md5 never
#   enters the pack dict, so keeping the V1 pin on the V3/V4/V6 fixtures
#   after making it a required key leaves their packs byte-identical; the
#   three pop("evidence_md5") lines were removed solely so those vectors
#   red - or pass - for their own tested reason, not for a missing key).
#
# Review patch 2026-12-12.  A spec whose JSON top level is not an object
#   (e.g. an array) used to escape _validate_spec_top with an uncaught
#   AttributeError - D1.4 typed fail-loud leaves no traceback path, so
#   object-ness is now the first check and selftest V10 pins it.
#
# T10 (2026-12-12, T10-R merged onto the v1.2 strict-key base).  An absolute
#   path dropped into the logical-name slot is a contract break (pathology
#   case three): when an evidence or pin file name misses the resolve map AND
#   carries a path separator, the red names the resolve-map disease instead
#   of a generic missing target.  Genuine missing-target reds keep their
#   original wording byte for byte.  Also T10-warning: post_deltas values
#   are bool/number/null only - a non-scalar (object/array/string) value
#   reds the spec naming the field instead of silently degrading to null.
#
# T12a batch form (2026-12-12, T10-R merged).  --spec-dir packs each
#   top-level *.json independently: one summary line per pack on stdout,
#   reds on stderr, a red pack fails alone while the others continue, exit 0
#   only when every pack is green.  A stale pack file left by an earlier run
#   is removed when its spec now reds, and the removal is named on the
#   summary line.
#
# Regression pins.  V1 happy pack md5 4996ab69456c2b114a3a8c2b8bdfdf5d and
#   drift pack md5 7ed20fa8584a610cd9d26e8a8c26bed7 stay byte-identical;
#   both are asserted in the selftest.
#
# T10-R vector numbering.  V1-V10 keep the v1.2 canonical names (V9 =
#   misplaced-with-empty-copy, V10 = non-object top level).  The v1.4
#   additions are V11 (non-scalar post_deltas red), V12 (resolve-map
#   wording + genuine-missing-target preservation), V13 (batch form).

import argparse
import hashlib
import io
import json
import os
import re
import sys
import tempfile

SCHEMA = "rocqwash-prm-pack/1"
DEFAULT_RUBRIC_VER = "R-PRM-1.2"
# U2-2 (proposal sec.2.1.1): a DRAFT rubric generation is refused as pack
# consumption.  The marker test is shape-only (ASCII draft, CJK 草案,
# case-insensitive) - it is mechanically decidable at pack time; the full
# "admitted generation" lookup belongs to the rubric half's sec.C.4
# machine-check block plus the calibration-ledger promotion line, not here.
DRAFT_MARKER_RE = re.compile(r"draft|草案", re.IGNORECASE)
DRIFT_WINDOW = 3
FACET_FIELDS = ("wound_closed", "gates_delta", "ledger_delta", "artifact_delta")
SPEC_TOP_KEYS = (
    "chain",
    "post_deltas",
    "action",
    "pre_state",
    "evidence",
    "evidence_md5",
    "resolve",
    "emit_paths",
)
REQUIRED_SPEC_TOP_KEYS = ("action", "evidence", "evidence_md5")
MISPLACED_EVIDENCE_MSG = "misplaced evidence: evidence/evidence_md5 must be spec top-level"
EMPTY_EVIDENCE_MSG = "empty evidence pack"
RESOLVE_MAP_RED = "logical name not in resolve map: %s (绝对路径禁入逻辑名位·见病理库案三)"

# Self-describing evidence-file pointer (PRM-FBUP-20261220 UPG-21, r1
# D.1 residual): a pack consumer can map evidence[].file back to its
# logical source without out-of-band knowledge of the builder, because
# the pack body now states the naming contract itself.  The wording
# deliberately avoids the substring "resolve" (the blindness-leak
# self-check greps the serialized pack for it) and carries no path
# values - only the contract.
EVIDENCE_FILE_RESOLUTION = (
    "evidence[].file carries the emitted name: the emit_paths value for "
    "the logical source name when the spec maps one, else the logical "
    "source name verbatim; the on-disk path never ships (blindness "
    "contract). A consumer holding the builder's name maps joins a file "
    "back to its logical source by inverting emit_paths, then to the "
    "on-disk source through the builder's private logical-to-path map."
)

# C01 cure (2026-12-15, v1.5).  Falsy scalars and wrong-shape values used to
#   ride the v1.2 required-key gate: _is_empty treated only None and
#   zero-length containers as empty, so evidence:false packed an empty
#   evidence pack at rc=0 (advance claimed off zero verified quotes) and
#   evidence_md5:false or a scalar action silently dropped the v1.2 pin
#   contract / carried a bare scalar into the blind judge pack; a dict or a
#   string in the evidence/evidence_md5 slot even crashed with a traceback
#   inside the pin and quote loops instead of a named red.  Now _is_empty
#   rejects every non-container scalar and _validate_spec_top demands the
#   exact shape (action: non-empty JSON object; evidence/evidence_md5:
#   non-empty JSON arrays) before the emptiness check, which keeps the v1.2
#   empty wording byte for byte for the correct-shape empty forms.  The
#   spec.get(...) or [] coercions at the pin and evidence loops are now
#   unreachable for the required keys (the gate above guarantees type and
#   content before build_pack iterates).  Regression pins: V1 and drift
#   kept their v1.5 values 64020ba2e1ae33a93a9b02feec07cb2e /
#   5a2733841655284c2614533c34014c9b at that increment; V14 pins the
#   falsy grid and the shape reds.
#
# UPG-21 (PRM-FBUP-20261220, v1.6).  Two increments.  (a) The pack body
#   now self-describes the evidence-file naming contract
#   (evidence_file_resolution, a constant string; no path values, no
#   builder-local facts) so a receipt consumer maps evidence[].file back
#   through the emit_paths map without out-of-band knowledge; the
#   wording avoids the literal substring the blindness self-check greps
#   for.  This changes pack bytes by design, so the frozen md5
#   regression pins were re-derived at this increment (V1 and drift
#   values updated below; the pin mechanics unchanged - same fixtures,
#   same assertion, new content key).  (b) cross_copy_warnings: a spec
#   under <root>/scripts/ with a divergent same-named twin at the work
#   root prints one PACK-WARN line naming both copies and rides the run
#   summary as "warnings" (key absent when empty); byte-identical
#   agreement stays silent.  V15 pins (a) with its leak-free negative
#   control; V16 pins (b) both ways.


def _fail(messages):
    for m in messages:
        sys.stderr.write("PACK-RED: " + m + "\n")
    sys.stderr.write("no pack written (fail loud)\n")
    return 1


def _md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_lines(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def _verify_quote(lines, volume_line, text):
    """Return (status, actual_line): ok | drift | miss against a source."""
    m = re.match(r"^L?(\d+)", str(volume_line).strip())
    if not m:
        return ("miss", None)
    n = int(m.group(1))
    want = str(text).strip()
    if 1 <= n <= len(lines) and want in lines[n - 1]:
        return ("ok", n)
    lo, hi = max(1, n - DRIFT_WINDOW), min(len(lines), n + DRIFT_WINDOW)
    for i in range(lo, hi + 1):
        if want in lines[i - 1]:
            return ("drift", i)
    return ("miss", None)


def _resolve_or_red(logical, index_label, resolve, reds):
    """Return the resolved path, or None after appending the red line.

    A resolve miss carrying a path separator is the logical-name disease
    (pathology case three) and gets the dedicated wording; a separator-free
    miss or a resolve hit whose file is missing keeps the original
    missing-target wording.
    """
    path = resolve.get(logical)
    if path is None:
        if isinstance(logical, str) and ("/" in logical or "\\" in logical):
            reds.append(RESOLVE_MAP_RED % logical)
        else:
            reds.append("%s target missing: %s" % (index_label, logical))
        return None
    if not os.path.isfile(path):
        reds.append("%s target missing: %s" % (index_label, logical))
        return None
    return path


def _check_post_deltas(post_deltas, reds):
    """Red every post_deltas value that is not bool/number/null, by name."""
    if not isinstance(post_deltas, dict):
        return
    for key in sorted(post_deltas, key=str):
        value = post_deltas[key]
        if value is None or isinstance(value, (bool, int, float)):
            continue
        reds.append(
            "post_deltas.%s must be bool/number/null, got %s"
            % (key, type(value).__name__)
        )


def _derive_claims(post_deltas):
    deltas = post_deltas if isinstance(post_deltas, dict) else {}
    claimed_facets = {k: deltas.get(k) for k in FACET_FIELDS}
    positive = any(
        (v is True) or (isinstance(v, (int, float)) and v > 0)
        for v in claimed_facets.values()
    )
    claimed_outcome = "advance-claimed" if positive else "no-advance-claimed"
    return claimed_outcome, claimed_facets


def _is_empty(value):
    """C01 cure (v1.5): True for None, every non-container scalar
    (bool/int/float/str - a bare scalar is no more usable as a required
    top-level key value than an empty container), and zero-length
    containers; False only for non-empty dict/list-like values.
    """
    if isinstance(value, (dict, list, tuple, set, frozenset)):
        return len(value) == 0
    return True


def _validate_spec_top(spec):
    """v1.2 strict spec top-level keys; return red messages (empty = clean).

    Order is deterministic: object-ness first (a non-dict JSON top level
    reds by name instead of crashing), then unknown keys (sorted), then the
    misplaced form, then required-key gaps in action/evidence/evidence_md5
    order, each required value shape-checked first (C01 v1.5: a bare scalar
    or wrong-shape container reds by name) and only then emptiness-checked
    (the v1.2 empty wording is preserved byte for byte for the
    correct-shape empty forms).
    """
    reds = []
    if not isinstance(spec, dict):
        reds.append(
            "spec top level must be a JSON object, got %s" % type(spec).__name__
        )
        return reds
    unknown = sorted(str(k) for k in spec.keys() if k not in SPEC_TOP_KEYS)
    if unknown:
        reds.append("unknown spec top-level key(s): " + ", ".join(unknown))
    post = spec.get("post_deltas")
    post = post if isinstance(post, dict) else {}
    misplaced = [k for k in ("evidence", "evidence_md5") if k in post]
    if misplaced:
        reds.append(MISPLACED_EVIDENCE_MSG)
    for key in REQUIRED_SPEC_TOP_KEYS:
        if key not in spec:
            if key in post:
                continue  # already reported as misplaced
            reds.append("missing required spec top-level key: %s" % key)
            continue
        want = dict if key == "action" else list
        if not isinstance(spec[key], want):
            reds.append(
                "required spec top-level key: %s must be a JSON %s, got %s"
                % (key, "object" if key == "action" else "array",
                   type(spec[key]).__name__)
            )
        elif _is_empty(spec[key]):
            reds.append(
                EMPTY_EVIDENCE_MSG
                if key == "evidence"
                else "empty required spec top-level key: %s" % key
            )
    return reds


def rubric_ver_reds(rubric_ver):
    """U2-2 rubric_ver admission guard (proposal sec.2.1.1): reds when the
    ver carries a DRAFT marker.

    DRAFT 禁消费: a pack stamped with a DRAFT rubric generation cites a
    promotion-pending rubric as if it were consumable - exactly the misuse
    the proposal's acceptance names ("a misused draft answers RED").  The
    refusal is verification red 1, named, before any pin or quote check.
    Non-DRAFT vers (including the built-in default) pass unchanged; their
    admitted-state question stays with the rubric half and the calibration
    ledger promotion row, never guessed here.
    """
    text = "" if rubric_ver is None else str(rubric_ver)
    if DRAFT_MARKER_RE.search(text):
        return [
            "rubric_ver %r carries a DRAFT marker: DRAFT rubric generations "
            "are refused as pack rubric_ver consumption (proposal sec.2.1.1 / "
            "U2-2); stamp the admitted generation instead" % text,
        ]
    return []


def build_pack(spec, rubric_ver):
    """Verify the spec and return (pack_dict, stats) or raise PackRed(messages)."""
    ver_reds = rubric_ver_reds(rubric_ver)
    if ver_reds:
        raise PackRed(ver_reds)
    key_reds = _validate_spec_top(spec)
    if key_reds:
        raise PackRed(key_reds)
    reds = []
    resolve = spec.get("resolve", {}) or {}
    emit = spec.get("emit_paths", {}) or {}
    for pin in spec.get("evidence_md5", []) or []:
        logical = pin.get("file")
        path = _resolve_or_red(logical, "md5 pin", resolve, reds)
        if path is None:
            continue
        actual = _md5_file(path)
        if actual.lower() != str(pin.get("md5", "")).lower():
            reds.append(
                "md5 pin mismatch %s expect=%s actual=%s"
                % (logical, pin.get("md5"), actual)
            )
    volumes = {}
    evidence_out = []
    for i, ev in enumerate(spec.get("evidence", []) or []):
        logical = ev.get("file")
        path = _resolve_or_red(logical, "evidence %d" % i, resolve, reds)
        if path is None:
            continue
        if logical not in volumes:
            volumes[logical] = _load_lines(path)
        lines = volumes[logical]
        status, actual = _verify_quote(lines, ev.get("volume_line", ev.get("line", 0)), ev.get("text", ""))
        if status == "miss":
            reds.append(
                "evidence %d quote miss at %s anchor %s: %s"
                % (i, logical, ev.get("volume_line"), str(ev.get("text"))[:80])
            )
            continue
        item = {
            "file": emit.get(logical, logical),
            "line": actual,
            "text": lines[actual - 1],
            "verify": status,
        }
        if ev.get("note"):
            item["note"] = ev.get("note")
        evidence_out.append(item)
    post_deltas = spec.get("post_deltas", {}) or {}
    _check_post_deltas(post_deltas, reds)
    if reds:
        raise PackRed(reds)
    claimed_outcome, claimed_facets = _derive_claims(post_deltas)
    pack = {
        "schema": SCHEMA,
        "rubric_ver": rubric_ver,
        "chain": spec.get("chain", {}),
        "pre_state": spec.get("pre_state", {}),
        "post_deltas": post_deltas,
        "claimed_outcome": claimed_outcome,
        "claimed_facets": claimed_facets,
        "action": spec.get("action", {}),
        "evidence": evidence_out,
        # UPG-21: the pack describes its own evidence-file naming
        # contract, so a receipt consumer resolves without out-of-band
        # knowledge (r1 section D.1 residual).
        "evidence_file_resolution": EVIDENCE_FILE_RESOLUTION,
    }
    stats = {
        "evidence_verified": sum(1 for e in evidence_out if e["verify"] == "ok"),
        "evidence_drift": sum(1 for e in evidence_out if e["verify"] == "drift"),
        "md5_pins": len(spec.get("evidence_md5", []) or []),
        # U3-25: the blindness-leak watch rides the stats, never the pack
        # body - the pack md5 bytes stay unchanged.
        "path_leak_warnings": path_leak_warnings(evidence_out),
    }
    return pack, stats


class PackRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def cross_copy_warnings(spec_path):
    """Typed cross-copy guard (PRM-FBUP-20261220 UPG-21 / CL-10): when the
    spec path sits under <root>/scripts/ and a same-named spec exists at
    the work root with different bytes, the divergence is named (both
    copies).  Byte-identical agreement stays silent; the guard is a
    warning family, never a red - the packed bytes stay the caller's
    chosen path."""
    warnings = []
    path = os.path.abspath(spec_path)
    parent = os.path.dirname(path)
    if os.path.basename(parent) != "scripts":
        return warnings
    twin = os.path.join(os.path.dirname(parent), os.path.basename(path))
    if not os.path.isfile(twin):
        return warnings
    with open(path, "rb") as handle:
        here_bytes = handle.read()
    with open(twin, "rb") as handle:
        twin_bytes = handle.read()
    if here_bytes == twin_bytes:
        return warnings
    warnings.append(
        "cross-copy spec divergence: %s and %s carry different bytes; "
        "reconcile before consumption" % (path, twin))
    return warnings


def _emit_warnings(warnings):
    """One PACK-WARN stderr line per warning; returns them for the summary."""
    for message in warnings:
        sys.stderr.write("PACK-WARN: %s\n" % message)
    return warnings


# U3-25 (PRM-FBUP3-20261229): blindness-leak watch.  The pack body carries
# no local paths by construction - but a verified quote rides its SOURCE
# line verbatim, and that line can embed a machine path (the
# pi-red32-029-prm-pack:3 leak: a coqc.exe command line inside a verified
# quote; the face answered GREEN while a seat-side scan caught it).  This
# is the face-teeth version of the three-wave blind-pack grep practice
# (017-pack:1).  It is a warning family, never a red: the quote still
# verifies and the pack still emits; the caller decides whether to
# re-quote.  The pattern vocabulary is pinned here (registered): Windows
# drive-letter faces, UNC share faces, and unix home-absolute faces.
# Warnings ride the run summary "warnings" key (absent when empty) - the
# pack md5 bytes are unchanged by design.
MACHINE_PATH_RE = re.compile(
    r"\b[A-Za-z]:[/\\][^\s\"']{0,120}"              # drive-letter face
    r"|\\\\[A-Za-z0-9_.-]+\\[^\s\"']{0,120}"        # unc share face
    r"|/(?:home|Users|root)/[A-Za-z0-9_.-]{1,64}"   # unix home-absolute face
)


def path_leak_warnings(evidence_out):
    """One warning message per evidence quote whose verified line carries a
    machine-path face (U3-25).  The message names the evidence index and
    the pattern family only - never the path value - so the warning
    itself stays blindness-safe."""
    out = []
    for i, item in enumerate(evidence_out):
        m = MACHINE_PATH_RE.search(item.get("text", ""))
        if m:
            head = m.group(0)
            family = ("drive-letter" if len(head) > 1 and head[1] == ":"
                      else "unc" if head.startswith("\\\\")
                      else "unix-home")
            out.append(
                "evidence %d quote carries a machine-path face (%s); the "
                "quote verified verbatim - re-quote or accept the leak"
                % (i, family))
    return out


def _write_json(path, payload):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)


def _pack_digest(pack):
    return hashlib.md5(json.dumps(pack, ensure_ascii=False, indent=1).encode("utf-8")).hexdigest()


def run(spec_path, out_path, rubric_ver):
    try:
        spec = json.load(open(spec_path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        sys.stderr.write("spec unreadable: %s\n" % exc)
        return 9
    warnings = _emit_warnings(cross_copy_warnings(spec_path))
    try:
        pack, stats = build_pack(spec, rubric_ver)
    except PackRed as red:
        return _fail(red.messages)
    warnings = warnings + _emit_warnings(stats.get("path_leak_warnings", []))
    payload = json.dumps(pack, ensure_ascii=False, indent=1)
    digest = hashlib.md5(payload.encode("utf-8")).hexdigest()
    if out_path:
        _write_json(out_path, pack)
    summary = {
        "pack_md5": digest,
        "pack": out_path or "",
        "claimed_outcome": pack["claimed_outcome"],
        "evidence_verified": stats["evidence_verified"],
        "evidence_drift": stats["evidence_drift"],
        "md5_pins": stats["md5_pins"],
    }
    if warnings:
        summary["warnings"] = warnings
    print(
        json.dumps(
            summary,
            ensure_ascii=False,
        )
    )
    return 0


def run_dir(dir_path, rubric_ver):
    """Batch form: pack every top-level *.json in dir_path; one red fails alone."""
    if not os.path.isdir(dir_path):
        sys.stderr.write("spec-dir not found: %s\n" % dir_path)
        return 2
    names = sorted(
        n
        for n in os.listdir(dir_path)
        if n.endswith(".json") and os.path.isfile(os.path.join(dir_path, n))
    )
    packs_dir = os.path.join(dir_path, "_packs")
    os.makedirs(packs_dir, exist_ok=True)
    all_green = True
    for name in names:
        out_path = os.path.join(packs_dir, name[: -len(".json")] + ".pack.json")
        spec_path = os.path.join(dir_path, name)
        try:
            spec = json.load(open(spec_path, encoding="utf-8"))
        except (OSError, ValueError) as exc:
            message = "spec unreadable: %s" % exc
            sys.stderr.write("PACK-RED: %s (%s)\n" % (message, name))
            print(
                json.dumps(
                    {"spec": name, "rc": 9, "pack": "", "pack_md5": "", "reds": [message]},
                    ensure_ascii=False,
                )
            )
            all_green = False
            continue
        warnings = _emit_warnings(cross_copy_warnings(spec_path))
        try:
            pack, stats = build_pack(spec, rubric_ver)
        except PackRed as red:
            for m in red.messages:
                sys.stderr.write("PACK-RED: %s (%s)\n" % (m, name))
            sys.stderr.write("no pack written for %s (fail loud)\n" % name)
            summary = {"spec": name, "rc": 1, "pack": "", "pack_md5": "", "reds": red.messages}
            if os.path.isfile(out_path):
                os.remove(out_path)
                summary["stale_pack_removed"] = True
            print(json.dumps(summary, ensure_ascii=False))
            all_green = False
            continue
        warnings = warnings + _emit_warnings(stats.get("path_leak_warnings", []))
        _write_json(out_path, pack)
        summary = {
            "spec": name,
            "rc": 0,
            "pack": out_path,
            "pack_md5": _pack_digest(pack),
            "claimed_outcome": pack["claimed_outcome"],
            "evidence_verified": stats["evidence_verified"],
            "evidence_drift": stats["evidence_drift"],
            "md5_pins": stats["md5_pins"],
        }
        if warnings:
            summary["warnings"] = warnings
        print(
            json.dumps(
                summary,
                ensure_ascii=False,
            )
        )
    return 0 if all_green else 1


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    def run_capture(spec_path, out_path):
        """Run() with stderr captured; returns (rc, stderr_text)."""
        buf = io.StringIO()
        old_err = sys.stderr
        sys.stderr = buf
        try:
            rc = run(spec_path, out_path, DEFAULT_RUBRIC_VER)
        finally:
            sys.stderr = old_err
        return rc, buf.getvalue()

    def capture_run(spec_dict, out_path):
        """Dump one spec dict to a temp file and run() with stderr captured."""
        cap_spec = os.path.join(work, "_cap_spec.json")
        json.dump(spec_dict, open(cap_spec, "w", encoding="utf-8"))
        return run_capture(cap_spec, out_path)

    def capture_dir(dir_p):
        """Run the batch form in-process with stdout captured."""
        buf = io.StringIO()
        old_out = sys.stdout
        sys.stdout = buf
        try:
            rc = run_dir(dir_p, DEFAULT_RUBRIC_VER)
        finally:
            sys.stdout = old_out
        return rc, buf.getvalue()

    work = tempfile.mkdtemp(prefix="prm_pack_selftest_")
    src = os.path.join(work, "volume.md")
    src_lines = [
        "# header",
        "step closed the wound with proof",
        "GAP-[X]-[y]-[1] maintained, out of this step's scope",
        "trailing line",
    ]
    with open(src, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(src_lines))
    probe = os.path.join(work, "probe.v")
    with open(probe, "w", encoding="utf-8", newline="\n") as f:
        f.write("From Stdlib Require Import Extraction.\n")

    # V1 happy path: advance-claimed, quote ok, md5 pin bites, pack written.
    spec = {
        "chain": {"chain_id": "c1", "chain_type": "repair", "step_no": 1, "round": 0},
        "post_deltas": {"wound_closed": True, "gates_delta": 3, "ledger_delta": None, "artifact_delta": None},
        "action": {"recipe_step_ref": "r", "auth_span": {"span": "s", "ok": True}},
        "pre_state": {},
        "evidence": [
            {"file": "vol", "volume_line": "L2", "text": "step closed the wound"},
            {"file": "probe", "volume_line": "L1", "text": "From Stdlib Require Import Extraction."},
        ],
        "evidence_md5": [{"file": "probe", "md5": hashlib.md5(open(probe, "rb").read()).hexdigest()}],
        "resolve": {"vol": src, "probe": probe},
        "emit_paths": {"vol": "volumes/volume.md", "probe": "probes/probe.v"},
    }
    spec_path = os.path.join(work, "spec.json")
    out1 = os.path.join(work, "pack1.json")
    json.dump(spec, open(spec_path, "w", encoding="utf-8"))
    rc1 = run(spec_path, out1, DEFAULT_RUBRIC_VER)
    check("V1 rc", rc1 == 0, "rc=%s" % rc1)
    pack = json.load(open(out1, encoding="utf-8"))
    check("V1 claimed_outcome", pack["claimed_outcome"] == "advance-claimed", pack["claimed_outcome"])
    check("V1 facets carry values", pack["claimed_facets"]["gates_delta"] == 3)
    check("V1 emit rename", pack["evidence"][0]["file"] == "volumes/volume.md")
    check("V1 no resolve leak", "resolve" not in json.dumps(pack))

    # Regression pin: V1 happy pack md5 is frozen across waves (T10-R).
    pack_md5_1 = _pack_digest(pack)
    check(
        "V1 pack md5 regression pin",
        pack_md5_1 == "4996ab69456c2b114a3a8c2b8bdfdf5d",
        pack_md5_1,
    )

    # V2 determinism: same spec bytes, same pack md5.
    out2 = os.path.join(work, "pack2.json")
    run(spec_path, out2, DEFAULT_RUBRIC_VER)
    check(
        "V2 deterministic",
        open(out1, "rb").read() == open(out2, "rb").read(),
    )

    # V3 no-advance derivation: all-null deltas map to the zero claim.
    spec3 = dict(spec)
    spec3["post_deltas"] = {"wound_closed": None, "gates_delta": None, "ledger_delta": None, "artifact_delta": None}
    spec3["evidence"] = spec["evidence"][:1]
    # v1.2: evidence_md5 is a required top-level key, so the fixture keeps
    # V1's valid pin; the pack dict excludes pins, so pack3 bytes are unchanged.
    spec_path3 = os.path.join(work, "spec3.json")
    json.dump(spec3, open(spec_path3, "w", encoding="utf-8"))
    out3 = os.path.join(work, "pack3.json")
    rc3 = run(spec_path3, out3, DEFAULT_RUBRIC_VER)
    pack3 = json.load(open(out3, encoding="utf-8"))
    check("V3 rc", rc3 == 0, "rc=%s" % rc3)
    check("V3 zero claim", pack3["claimed_outcome"] == "no-advance-claimed", pack3["claimed_outcome"])
    check("V3 facets all null", all(v is None for v in pack3["claimed_facets"].values()))

    # V4 quote mismatch fails loud, no out written.
    spec4 = dict(spec)
    spec4["evidence"] = [{"file": "vol", "volume_line": "L99", "text": "not in the volume"}]
    # v1.2: pin kept (required key); the pin verifies clean, so the red is
    # still the quote miss itself, byte-identical message to v1.1.
    spec_path4 = os.path.join(work, "spec4.json")
    json.dump(spec4, open(spec_path4, "w", encoding="utf-8"))
    out4 = os.path.join(work, "pack4.json")
    rc4 = run(spec_path4, out4, DEFAULT_RUBRIC_VER)
    check("V4 red rc", rc4 == 1, "rc=%s" % rc4)
    check("V4 no pack written", not os.path.isfile(out4))

    # V5 md5-pin mismatch fails loud.
    spec5 = dict(spec)
    spec5["evidence_md5"] = [{"file": "probe", "md5": "0" * 32}]
    spec_path5 = os.path.join(work, "spec5.json")
    json.dump(spec5, open(spec_path5, "w", encoding="utf-8"))
    rc5 = run(spec_path5, os.path.join(work, "pack5.json"), DEFAULT_RUBRIC_VER)
    check("V5 pin red rc", rc5 == 1, "rc=%s" % rc5)

    # V6 drift window: anchor off by one is recorded as drift, not red.
    spec6 = dict(spec)
    spec6["evidence"] = [{"file": "vol", "volume_line": "L1", "text": "step closed the wound"}]
    # v1.2: pin kept (required key); pins never enter the pack dict, so the
    # drift pack md5 5a2733841655284c2614533c34014c9b is byte-unchanged.
    spec_path6 = os.path.join(work, "spec6.json")
    json.dump(spec6, open(spec_path6, "w", encoding="utf-8"))
    out6 = os.path.join(work, "pack6.json")
    rc6 = run(spec_path6, out6, DEFAULT_RUBRIC_VER)
    pack6 = json.load(open(out6, encoding="utf-8"))
    check("V6 rc", rc6 == 0, "rc=%s" % rc6)
    check("V6 drift recorded", pack6["evidence"][0]["verify"] == "drift" and pack6["evidence"][0]["line"] == 2)

    # Regression pin: the drift fixture pack md5 is frozen across waves (T10-R).
    pack_md5_6 = _pack_digest(pack6)
    check(
        "drift pack md5 regression pin",
        pack_md5_6 == "7ed20fa8584a610cd9d26e8a8c26bed7",
        pack_md5_6,
    )

    # V7 misplaced form (v1.2, ZT21 C7/W0): evidence/evidence_md5 only
    # inside post_deltas reds the spec naming the misplacement, no out.
    spec7 = dict(spec)
    post7 = {"wound_closed": True, "gates_delta": 3, "ledger_delta": None, "artifact_delta": None}
    post7["evidence"] = spec["evidence"]
    post7["evidence_md5"] = spec["evidence_md5"]
    spec7["post_deltas"] = post7
    spec7.pop("evidence")
    spec7.pop("evidence_md5")
    spec_path7 = os.path.join(work, "spec7.json")
    json.dump(spec7, open(spec_path7, "w", encoding="utf-8"))
    out7 = os.path.join(work, "pack7.json")
    rc7, err7 = run_capture(spec_path7, out7)
    check("V7 red rc", rc7 == 1, "rc=%s" % rc7)
    check("V7 misplaced named", "misplaced evidence" in err7, err7.strip().splitlines()[:1])
    check("V7 no pack written", not os.path.isfile(out7))

    # V8 empty evidence (v1.2): an empty top-level evidence list reds the
    # spec as an empty evidence pack, no out written.
    spec8 = dict(spec)
    spec8["evidence"] = []
    spec_path8 = os.path.join(work, "spec8.json")
    json.dump(spec8, open(spec_path8, "w", encoding="utf-8"))
    out8 = os.path.join(work, "pack8.json")
    rc8, err8 = run_capture(spec_path8, out8)
    check("V8 red rc", rc8 == 1, "rc=%s" % rc8)
    check("V8 empty evidence named", "empty evidence" in err8, err8.strip().splitlines()[:1])
    check("V8 no pack written", not os.path.isfile(out8))

    # V9 misplaced form with an empty top-level copy left in place (v1.2,
    # machine-gate vector of 2026-12-12): the keys are never legal inside
    # post_deltas, so the W0 red names the misplacement even though empty
    # top-level evidence/evidence_md5 are present, no out written.
    spec9 = dict(spec)
    spec9["evidence"] = []
    spec9["evidence_md5"] = []
    post9 = dict(post7)
    post9["evidence"] = spec["evidence"]
    post9["evidence_md5"] = spec["evidence_md5"]
    spec9["post_deltas"] = post9
    spec_path9 = os.path.join(work, "spec9.json")
    json.dump(spec9, open(spec_path9, "w", encoding="utf-8"))
    out9 = os.path.join(work, "pack9.json")
    rc9, err9 = run_capture(spec_path9, out9)
    check("V9 red rc", rc9 == 1, "rc=%s" % rc9)
    check("V9 misplaced named", "misplaced evidence" in err9, err9.strip().splitlines()[:1])
    check("V9 no pack written", not os.path.isfile(out9))

    # V10 non-object spec top level (review patch 2026-12-12): a JSON array
    # at the spec top level reds named-field rc1 in a single line - no
    # traceback - and no out is written.
    spec_path10 = os.path.join(work, "spec10.json")
    with open(spec_path10, "w", encoding="utf-8") as f:
        f.write("[1, 2, 3]")
    out10 = os.path.join(work, "pack10.json")
    rc10, err10 = run_capture(spec_path10, out10)
    check("V10 red rc", rc10 == 1, "rc=%s" % rc10)
    check(
        "V10 named single-line",
        len(err10.strip().splitlines()) == 2
        and err10.strip().splitlines()[0]
        == "PACK-RED: spec top level must be a JSON object, got list"
        and "no pack written" in err10,
        err10.strip().splitlines()[:1],
    )
    check("V10 no pack written", not os.path.isfile(out10))

    # V11 (v1.4 T10-warning): a non-scalar post_deltas value reds the spec
    # naming the field, no pack written; bool/number/null keep packing
    # verbatim (0.5 and False carried through claimed_facets).
    for bad in ({"over": 1}, ["x"], "not-a-number"):
        spec11 = dict(spec)
        spec11["post_deltas"] = {
            "wound_closed": bad,
            "gates_delta": None,
            "ledger_delta": None,
            "artifact_delta": None,
        }
        out11 = os.path.join(work, "pack11.json")
        rc11, err11 = capture_run(spec11, out11)
        check("V11 red rc", rc11 == 1, "rc=%s" % rc11)
        check(
            "V11 names field",
            "post_deltas.wound_closed must be bool/number/null" in err11,
            err11.strip().splitlines()[:1],
        )
        check("V11 no pack written", not os.path.isfile(out11))
    spec11b = dict(spec)
    spec11b["post_deltas"] = {"wound_closed": None, "gates_delta": 0.5, "ledger_delta": 0, "artifact_delta": False}
    out11b = os.path.join(work, "pack11b.json")
    rc11b, err11b = capture_run(spec11b, out11b)
    check("V11 scalars pass", rc11b == 0, "rc=%s err=%s" % (rc11b, err11b.strip().splitlines()[:1]))
    pack11b = json.load(open(out11b, encoding="utf-8"))
    check(
        "V11 scalar values carried verbatim",
        pack11b["claimed_facets"]["gates_delta"] == 0.5
        and pack11b["claimed_facets"]["artifact_delta"] is False,
        json.dumps(pack11b["claimed_facets"]),
    )

    # V12 (v1.4 T10-wording): a path separator in an unresolved logical name
    # reds the resolve-map wording; a separator-free miss and the pin loop
    # keep their own faces (genuine missing-target reds byte-unchanged).
    spec12 = dict(spec)
    spec12["evidence"] = [{"file": "/abs/vol.md", "volume_line": "L2", "text": "step closed the wound"}]
    rc12, err12 = capture_run(spec12, os.path.join(work, "pack12.json"))
    check("V12 red rc", rc12 == 1, "rc=%s" % rc12)
    check(
        "V12 resolve-map wording",
        "logical name not in resolve map: /abs/vol.md (绝对路径禁入逻辑名位·见病理库案三)" in err12,
        err12.strip().splitlines()[:1],
    )
    spec12b = dict(spec12)
    spec12b["evidence"] = [{"file": "ghost", "volume_line": "L2", "text": "step closed the wound"}]
    rc12b, err12b = capture_run(spec12b, os.path.join(work, "pack12b.json"))
    check(
        "V12 genuine missing-target red kept",
        rc12b == 1 and "evidence 0 target missing: ghost" in err12b,
        err12b.strip().splitlines()[:1],
    )
    spec12c = dict(spec12)
    spec12c["evidence_md5"] = [{"file": "/abs/probe.v", "md5": "0" * 32}]
    rc12c, err12c = capture_run(spec12c, os.path.join(work, "pack12c.json"))
    check(
        "V12 pin family same wording",
        rc12c == 1 and "logical name not in resolve map: /abs/probe.v" in err12c,
        err12c.strip().splitlines()[:1],
    )

    # V13 (v1.4 T12a batch): --spec-dir packs each top-level json; one red
    # pack fails alone (no pack written) while the green pack still lands
    # with the same md5 as the single-spec form; exit 1.  An all-green dir
    # exits 0.
    batch = os.path.join(work, "batch")
    os.makedirs(batch)
    json.dump(dict(spec), open(os.path.join(batch, "a_green.json"), "w", encoding="utf-8"))
    bad13 = dict(spec)
    bad13["evidence"] = [{"file": "vol", "volume_line": "L99", "text": "not in the volume"}]
    json.dump(bad13, open(os.path.join(batch, "b_red.json"), "w", encoding="utf-8"))
    rc13, out13 = capture_dir(batch)
    lines13 = [json.loads(l) for l in out13.splitlines() if l.strip()]
    check("V13 partial rc", rc13 == 1, "rc=%s" % rc13)
    check("V13 one summary line per pack", len(lines13) == 2, str(len(lines13)))
    check(
        "V13 green pack landed",
        os.path.isfile(os.path.join(batch, "_packs", "a_green.pack.json")),
    )
    check(
        "V13 red pack not written",
        not os.path.isfile(os.path.join(batch, "_packs", "b_red.pack.json")),
    )
    check("V13 line rcs", [l["rc"] for l in lines13] == [0, 1], str([l.get("rc") for l in lines13]))
    check(
        "V13 batch md5 equals single-form pin",
        lines13[0].get("pack_md5") == "4996ab69456c2b114a3a8c2b8bdfdf5d",
        str(lines13[0].get("pack_md5")),
    )
    batch2 = os.path.join(work, "batch2")
    os.makedirs(batch2)
    json.dump(dict(spec), open(os.path.join(batch2, "only.json"), "w", encoding="utf-8"))
    rc13b, out13b = capture_dir(batch2)
    lines13b = [json.loads(l) for l in out13b.splitlines() if l.strip()]
    check("V13 all-green rc", rc13b == 0, "rc=%s" % rc13b)
    check("V13 all-green pack landed", os.path.isfile(os.path.join(batch2, "_packs", "only.pack.json")))
    check("V13 all-green one line", len(lines13b) == 1 and lines13b[0]["rc"] == 0, out13b.strip()[:120])

    # V14 (v1.5 C01 cure): falsy scalars and wrong-shape values for the
    # required top-level keys red by name (rc 1, no pack written, never a
    # traceback); the correct-shape empty containers keep their v1.2 red
    # wording byte for byte.
    for key in ("action", "evidence", "evidence_md5"):
        for bad in (False, 0, "", None):
            spec14 = dict(spec)
            spec14[key] = bad
            out14 = os.path.join(work, "pack14.json")
            rc14, err14 = capture_run(spec14, out14)
            check("V14 falsy rc %s=%r" % (key, bad), rc14 == 1, "rc=%s" % rc14)
            check(
                "V14 falsy named %s=%r" % (key, bad),
                err14.startswith("PACK-RED:") and not os.path.isfile(out14),
                err14.strip().splitlines()[:1],
            )
    for key, bad, want in (
        ("action", [], "must be a JSON object"),
        ("evidence", {}, "must be a JSON array"),
        ("evidence_md5", {"file": "x"}, "must be a JSON array"),
    ):
        spec14b = dict(spec)
        spec14b[key] = bad
        out14b = os.path.join(work, "pack14b.json")
        rc14b, err14b = capture_run(spec14b, out14b)
        check("V14 shape rc %s" % key, rc14b == 1, "rc=%s" % rc14b)
        check(
            "V14 shape named %s" % key,
            want in err14b and "Traceback" not in err14b,
            err14b.strip().splitlines()[:1],
        )
        check("V14 shape no pack %s" % key, not os.path.isfile(out14b))
    for key, want, empty in (
        ("evidence", EMPTY_EVIDENCE_MSG, []),
        ("evidence_md5", "empty required spec top-level key: evidence_md5", []),
        ("action", "empty required spec top-level key: action", {}),
    ):
        spec14c = dict(spec)
        spec14c[key] = empty
        out14c = os.path.join(work, "pack14c.json")
        rc14c, err14c = capture_run(spec14c, out14c)
        check(
            "V14 empty wording kept %s" % key,
            rc14c == 1 and want in err14c,
            err14c.strip().splitlines()[:1],
        )

    # V15 (v1.6 UPG-21a): the pack body self-describes the evidence-file
    # naming contract, and the pointer carries no leak - no resolve-key
    # value, no on-disk path (negative control rides the same pack).
    check(
        "V15 evidence-file pointer present",
        pack.get("evidence_file_resolution") == EVIDENCE_FILE_RESOLUTION
        and "emit_paths" in pack["evidence_file_resolution"],
        str(pack.get("evidence_file_resolution"))[:80],
    )
    pack15_text = json.dumps(pack, ensure_ascii=False)
    check(
        "V15 pointer leak-free negative control",
        "resolve" not in pack15_text
        and src not in pack15_text
        and probe not in pack15_text
        and work not in pack15_text,
        [t for t in (src, probe, work) if t in pack15_text],
    )

    # V16 (v1.6 UPG-21b): a scripts/ spec with a divergent same-named
    # twin at the work root warns naming both copies; a byte-identical
    # twin stays silent (negative control).
    def run_capture16(spec_path, out_path):
        buf_out = io.StringIO()
        buf_err = io.StringIO()
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = buf_out, buf_err
        try:
            rc = run(spec_path, out_path, DEFAULT_RUBRIC_VER)
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        return rc, buf_out.getvalue(), buf_err.getvalue()

    scripts_dir = os.path.join(work, "scripts")
    os.makedirs(scripts_dir)
    spec_scripts = os.path.join(scripts_dir, "twin.json")
    json.dump(spec, open(spec_scripts, "w", encoding="utf-8"))
    spec_twin_same = os.path.join(work, "twin.json")
    json.dump(spec, open(spec_twin_same, "w", encoding="utf-8"))
    rc16a, out16a, err16a = run_capture16(spec_scripts,
                                          os.path.join(work, "pack16a.json"))
    summary16a = [json.loads(l) for l in out16a.splitlines() if l.strip()]
    check(
        "V16 identical twin silent",
        rc16a == 0 and "PACK-WARN" not in err16a
        and "warnings" not in summary16a[0],
        err16a.strip().splitlines()[:1],
    )
    divergent = dict(spec)
    divergent["post_deltas"] = {"wound_closed": False, "gates_delta": 1,
                                "ledger_delta": None, "artifact_delta": None}
    json.dump(divergent, open(spec_twin_same, "w", encoding="utf-8"))
    rc16b, out16b, err16b = run_capture16(spec_scripts,
                                          os.path.join(work, "pack16b.json"))
    summary16b = [json.loads(l) for l in out16b.splitlines() if l.strip()]
    check(
        "V16 divergent twin warns both copies",
        rc16b == 0
        and "PACK-WARN: cross-copy spec divergence" in err16b
        and os.path.abspath(spec_scripts) in err16b
        and os.path.abspath(spec_twin_same) in err16b
        and bool(summary16b[0].get("warnings"))
        and "cross-copy spec divergence" in summary16b[0]["warnings"][0],
        err16b.strip().splitlines()[:1],
    )

    # V17 (v1.7 U2-2): a DRAFT-marked rubric_ver is refused as pack
    # consumption (fail loud before any pin or quote check, no out
    # written); the non-draft negative control stays rc 0; the implicit
    # --rubric-ver CLI path names the built-in default on stderr while the
    # pack bytes stay identical to the explicit-default run.
    cap_spec17 = os.path.join(work, "_cap_spec17.json")
    json.dump(spec, open(cap_spec17, "w", encoding="utf-8"))
    for marker in ("R-PRM-1.4-draft", "R-PRM-1.4-r2-DRAFT", "R-PRM-1.4-草案"):
        out17 = os.path.join(work, "pack17_%d.json" % len(marker))
        buf_err17 = io.StringIO()
        old_err17 = sys.stderr
        sys.stderr = buf_err17
        try:
            rc17 = run(cap_spec17, out17, marker)
        finally:
            sys.stderr = old_err17
        check(
            "V17 DRAFT refused %s" % marker,
            rc17 == 1 and not os.path.isfile(out17)
            and "DRAFT marker" in buf_err17.getvalue()
            and marker in buf_err17.getvalue(),
            "rc=%s err=%r" % (rc17, buf_err17.getvalue().strip().splitlines()[:1]),
        )
    out17neg = os.path.join(work, "pack17_neg.json")
    rc17neg = run(cap_spec17, out17neg, "R-PRM-1.4")
    check(
        "V17 non-draft negative control",
        rc17neg == 0 and os.path.isfile(out17neg),
        "rc=%s" % rc17neg,
    )
    out17_exp = os.path.join(work, "pack17_explicit_default.json")
    rc17exp = run(cap_spec17, out17_exp, DEFAULT_RUBRIC_VER)
    check(
        "V17 explicit-default control green",
        rc17exp == 0 and os.path.isfile(out17_exp),
        "rc=%s" % rc17exp,
    )
    pack17_exp_bytes = open(out17_exp, "rb").read()
    out17_def = os.path.join(work, "pack17_def.json")
    buf_out17 = io.StringIO()
    buf_err17 = io.StringIO()
    old_out17, old_err17 = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = buf_out17, buf_err17
    try:
        rc17def = main(["--spec", cap_spec17, "--out", out17_def])
    finally:
        sys.stdout, sys.stderr = old_out17, old_err17
    check(
        "V17 implicit default named on stderr",
        rc17def == 0
        and "PACK-WARN: --rubric-ver not given" in buf_err17.getvalue()
        and DEFAULT_RUBRIC_VER in buf_err17.getvalue(),
        "rc=%s err=%r" % (rc17def, buf_err17.getvalue().strip().splitlines()[:1]),
    )
    check(
        "V17 implicit default pack bytes identical",
        open(out17_def, "rb").read() == pack17_exp_bytes,
    )

    # V18 (v1.8 U3-25): an evidence quote whose verified source line
    # carries a machine-path face prints one PACK-WARN naming the evidence
    # index and the pattern family (never the path value), rides the
    # summary "warnings" key, and the pack still emits rc 0 with the pack
    # body unchanged by the watch (the leak rides the quote text, exactly
    # the pi-red32-029-prm-pack:3 leak shape).  Negative control: a clean
    # quote set stays warning-free.
    leak_line = "ran D:/tools/coqc.exe -q fixture.v"
    src18 = os.path.join(work, "vol18.md")
    with open(src18, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(["# header", leak_line, "clean tail line"]))
    spec18 = dict(spec)
    spec18["evidence"] = [
        {"file": "vol18", "volume_line": "L2", "text": "D:/tools/coqc.exe"},
    ]
    spec18["evidence_md5"] = spec["evidence_md5"]
    spec18["resolve"] = {"vol18": src18, "probe": probe}
    spec_path18 = os.path.join(work, "spec18.json")
    json.dump(spec18, open(spec_path18, "w", encoding="utf-8"))
    out18 = os.path.join(work, "pack18.json")
    buf_out18 = io.StringIO()
    buf_err18 = io.StringIO()
    old_out18, old_err18 = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = buf_out18, buf_err18
    try:
        rc18 = run(spec_path18, out18, DEFAULT_RUBRIC_VER)
    finally:
        sys.stdout, sys.stderr = old_out18, old_err18
    summary18 = [json.loads(l) for l in buf_out18.getvalue().splitlines() if l.strip()]
    check(
        "V18 leak warns and pack still emits",
        rc18 == 0 and os.path.isfile(out18)
        and "PACK-WARN: evidence 0 quote carries a machine-path face "
            "(drive-letter)" in buf_err18.getvalue()
        and bool(summary18) and bool(summary18[0].get("warnings"))
        and "drive-letter" in summary18[0]["warnings"][0]
        and "D:/tools" not in summary18[0]["warnings"][0],
        "rc=%s err=%r" % (rc18, buf_err18.getvalue().strip().splitlines()[:1]),
    )
    pack18 = json.load(open(out18, encoding="utf-8"))
    check(
        "V18 leak rides quote verbatim in pack body",
        pack18["evidence"][0]["text"] == leak_line
        and "warnings" not in json.dumps(pack18),
        pack18["evidence"][0]["text"][:40],
    )
    spec18n = dict(spec)
    spec18n["evidence"] = [
        {"file": "vol18", "volume_line": "L3", "text": "clean tail line"},
    ]
    spec18n["resolve"] = {"vol18": src18, "probe": probe}
    spec_path18n = os.path.join(work, "spec18n.json")
    json.dump(spec18n, open(spec_path18n, "w", encoding="utf-8"))
    out18n = os.path.join(work, "pack18n.json")
    buf_err18n = io.StringIO()
    old_err18n = sys.stderr
    sys.stderr = buf_err18n
    try:
        rc18n = run(spec_path18n, out18n, DEFAULT_RUBRIC_VER)
    finally:
        sys.stderr = old_err18n
    check(
        "V18 clean quotes stay warning-free",
        rc18n == 0 and "PACK-WARN" not in buf_err18n.getvalue(),
        "rc=%s err=%r" % (rc18n, buf_err18n.getvalue().strip().splitlines()[:1]),
    )

    print("prm_pack selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass   # in-process capture streams carry no reconfigure
    parser = argparse.ArgumentParser(description="PRM evidence-pack packer face")
    parser.add_argument("--spec", help="pack spec json (required unless --spec-dir/--selftest)")
    parser.add_argument("--spec-dir", help="batch form: pack every top-level *.json in this dir")
    parser.add_argument("--out", help="emit the pack json to this path (single-spec form only)")
    parser.add_argument("--rubric-ver", default=None, help="rubric version stamped into the pack (default: the built-in %s; an implicit run names the default on stderr before stamping it)" % DEFAULT_RUBRIC_VER)
    parser.add_argument("--selftest", action="store_true", help="run the frozen fixture group in-process and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if args.spec and args.spec_dir:
        parser.error("--spec and --spec-dir are mutually exclusive")
    if not args.spec and not args.spec_dir:
        parser.error("--spec or --spec-dir is required unless --selftest")
    rubric_ver = args.rubric_ver
    if rubric_ver is None:
        # U2-2: the corpus caught packs silently carrying the built-in
        # default while the wave pin differed - the implicit stamp is now
        # named loudly on stderr before it happens (pack bytes unchanged).
        rubric_ver = DEFAULT_RUBRIC_VER
        sys.stderr.write(
            "PACK-WARN: --rubric-ver not given; stamping the built-in "
            "default %s (pass --rubric-ver explicitly to pin the "
            "generation)\n" % DEFAULT_RUBRIC_VER
        )
    if args.spec_dir:
        return run_dir(args.spec_dir, rubric_ver)
    return run(args.spec, args.out, rubric_ver)


if __name__ == "__main__":
    sys.exit(main())
