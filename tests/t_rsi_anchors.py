#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_rsi_anchors.py - SETCI-RSI eight-anchor smoke case (tests/ case #95).

Purpose.  Suite smoke for the SETCI-RSI system's frozen external anchor
  file RSI-SetCI/system-core/anchors.json (schema setci-rsi-anchors/1):
  re-measure the md5 of every pinned anchor path under RSI-SetCI/ (the
  resolve root is the RSI-SetCI tree root; the anchors file itself lives
  at RSI-SetCI/system-core/anchors.json) and red loudly on any mismatch.
  This is the K4 external-anchor law ("every wave init gate
  re-measures these md5s; mismatch = redline stop") wired into the standing
  suite roster, so anchor drift is caught on every suite run on both CI
  faces instead of only at wave init.

Interface.  `python3 tests/t_rsi_anchors.py` (no flags; ROCWASH_PY picks the
  interpreter up-stack).  Zero network; zero writes (read-only over the
  in-tree RSI-SetCI/ tree); zero compilation (byte-level md5 only).

Dependencies.  Python 3 standard library only (hashlib, json, os, sys).

Evidence.  Frozen expectation pinned 2026-12-20 (PRM-REM-20261220 wave,
  remit-branch seat): the anchors file declares exactly 8 anchors -
  contract.json, CHARTER.md, errors/registry.json, wf-setci-rsi.dwf.ts,
  candidates/README.md, judge/pack-spec-template.json, CANON.md,
  prescriptions.md - and all 8 re-measured md5s match their pins on the
  landing tree (8/8 MATCH, verified before the case was wired).
  Re-pinned 2026-12-23 (RW-UPG4-20261223 wave, impl4-batchD-rsi seat):
  per the single-tree adjudication (C-2; audit rows RED-RSI-001/002/004 +
  AUDIT-MASTER-20261222.md section-3 item 7) the frozen expectation now
  measures the RSI-SetCI/ root - the living in-repo canon carrying the
  2026-12-23 dated amendment - instead of the frozen E12-era snapshot at
  the old tree; the anchor count stays 8 (EXPECTED_ANCHOR_COUNT=8), so
  the verdict-log literal stays valid.

Exit-codes.  0 = anchors file present, exactly 8 anchors, every re-measured
  md5 matches its pin; 1 = red (absent/unparsable anchors file, anchor
  count off 8, missing anchor file, or any md5 mismatch - every mismatch
  named by anchor path on stdout, fail loud, nothing suppressed).
"""
import hashlib
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RSI_SYSTEM = os.path.join(REPO, "RSI-SetCI")
ANCHORS_FILE = os.path.join(RSI_SYSTEM, "system-core", "anchors.json")
EXPECTED_ANCHOR_COUNT = 8


def main():
    if not os.path.isfile(ANCHORS_FILE):
        print("FAIL: RSI-SetCI/system-core/anchors.json absent (the SETCI-RSI anchor "
              "file is an in-tree canon; its absence is a redline stop)")
        return 1
    try:
        with open(ANCHORS_FILE, "r", encoding="utf-8") as handle:
            doc = json.load(handle)
    except (OSError, ValueError) as exc:
        print("FAIL: RSI-SetCI/system-core/anchors.json unparsable: %s" % exc)
        return 1
    if not isinstance(doc, dict) or doc.get("schema") != "setci-rsi-anchors/1":
        print("FAIL: anchors.json schema is %r, expected "
              "'setci-rsi-anchors/1'" % (doc.get("schema") if isinstance(doc, dict) else type(doc).__name__))
        return 1
    anchors = doc.get("anchors")
    if not isinstance(anchors, dict) or not anchors:
        print("FAIL: anchors.json carries no anchors object")
        return 1
    if len(anchors) != EXPECTED_ANCHOR_COUNT:
        print("FAIL: anchors.json declares %d anchors, the frozen eight-"
              "anchor roster expects %d (amend only by a dated amendment, "
              "then re-pin this case's EXPECTED_ANCHOR_COUNT loud)"
              % (len(anchors), EXPECTED_ANCHOR_COUNT))
        return 1
    reds = []
    for rel, pin in sorted(anchors.items()):
        if not isinstance(pin, str) or len(pin) != 32:
            reds.append("%s: pin is not an md5 hex digest (%r)" % (rel, pin))
            continue
        anchor_path = os.path.join(RSI_SYSTEM, rel)
        real_dir = os.path.realpath(RSI_SYSTEM)
        if os.path.realpath(os.path.abspath(anchor_path)) != os.path.join(real_dir, rel.replace("/", os.sep)):
            reds.append("%s: path escapes RSI-SetCI/" % rel)
            continue
        if not os.path.isfile(anchor_path):
            reds.append("%s: anchor file absent under RSI-SetCI/" % rel)
            continue
        with open(anchor_path, "rb") as handle:
            real_md5 = hashlib.md5(handle.read()).hexdigest()
        if real_md5 != pin:
            reds.append("%s: md5 mismatch pin=%s real=%s (redline stop: "
                        "re-pin by a dated amendment only)" % (rel, pin, real_md5))
        else:
            print("PASS: %-32s md5=%s" % (rel, real_md5))
    if reds:
        for red in reds:
            print("FAIL: %s" % red)
        print("rsi eight-anchor smoke: %d/%d anchors verified, %d red(s)"
              % (EXPECTED_ANCHOR_COUNT - len(reds), EXPECTED_ANCHOR_COUNT, len(reds)))
        return 1
    print("rsi eight-anchor smoke: 8/8 anchors verified (schema "
          "setci-rsi-anchors/1, minted %s)" % doc.get("minted", "?"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
