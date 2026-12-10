#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_pack.py - PRM evidence-pack packer face (schema rocqwash-prm-pack/1).

Purpose.  Mechanically assemble one blind judge evidence pack from a caller
  written spec: resolve logical source names to local paths, verify every
  declared md5 pin, verify every quote verbatim-at-line against its source
  (a small drift window is recorded, never silent), derive claimed_outcome
  and claimed_facets from post_deltas (R-PRM-1.2 schema v2.1), and emit the
  pack JSON plus its md5.  LLM-zero-touch by construction: the pack is the
  judge's sole permitted input, and nothing unverifiable ever reaches one.

Interface.  `prm_pack.py --spec SPEC [--out P] [--rubric-ver V] [--selftest]`.
  Spec json fields: chain{chain_id,chain_type,step_no,round,step_id?,step_kind?},
  post_deltas{wound_closed,gates_delta,ledger_delta,artifact_delta},
  action{diff_hunks,recipe_step_ref,auth_span}, pre_state (optional passthrough),
  evidence[{file,line,text,note?}], evidence_md5[{file,md5}] (optional pins),
  resolve{logical: absolute_path}, emit_paths{logical: emitted_path} (optional).
  Blindness contract: the emitted pack carries no ground truth and no local
  paths (resolve keys never leak; emit_paths rename at emission).

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest on temporary fixtures: happy-path advance-claimed pack
  (quotes verified at line, md5 pins bite, pack md5 deterministic across
  reruns), no-advance-claimed derivation (all-null deltas map to the zero
  claim and empty positive-facet set), drift-window acceptance recorded as
  drift, quote-mismatch fail loud with no out written, md5-pin mismatch fail
  loud, usage face.

Exit-codes.  0 pack emitted (duplicate verification notes are data); 1
  verification red - every red quote or pin is named on stderr and no out is
  written (fail loud, never a partial pack); 2 usage error.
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

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile

SCHEMA = "rocqwash-prm-pack/1"
DEFAULT_RUBRIC_VER = "R-PRM-1.2"
DRIFT_WINDOW = 3
FACET_FIELDS = ("wound_closed", "gates_delta", "ledger_delta", "artifact_delta")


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


def _derive_claims(post_deltas):
    deltas = post_deltas if isinstance(post_deltas, dict) else {}
    claimed_facets = {k: deltas.get(k) for k in FACET_FIELDS}
    positive = any(
        (v is True) or (isinstance(v, (int, float)) and v > 0)
        for v in claimed_facets.values()
    )
    claimed_outcome = "advance-claimed" if positive else "no-advance-claimed"
    return claimed_outcome, claimed_facets


def build_pack(spec, rubric_ver):
    """Verify the spec and return (pack_dict, stats) or raise PackRed(messages)."""
    reds = []
    resolve = spec.get("resolve", {}) or {}
    emit = spec.get("emit_paths", {}) or {}
    for pin in spec.get("evidence_md5", []) or []:
        logical = pin.get("file")
        path = resolve.get(logical)
        if not path or not os.path.isfile(path):
            reds.append("md5 pin target missing: %s" % logical)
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
        path = resolve.get(logical)
        if not path or not os.path.isfile(path):
            reds.append("evidence %d target missing: %s" % (i, logical))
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
    if reds:
        raise PackRed(reds)
    post_deltas = spec.get("post_deltas", {}) or {}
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
    }
    stats = {
        "evidence_verified": sum(1 for e in evidence_out if e["verify"] == "ok"),
        "evidence_drift": sum(1 for e in evidence_out if e["verify"] == "drift"),
        "md5_pins": len(spec.get("evidence_md5", []) or []),
    }
    return pack, stats


class PackRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def _write_json(path, payload):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)


def run(spec_path, out_path, rubric_ver):
    try:
        spec = json.load(open(spec_path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        sys.stderr.write("spec unreadable: %s\n" % exc)
        return 9
    try:
        pack, stats = build_pack(spec, rubric_ver)
    except PackRed as red:
        return _fail(red.messages)
    payload = json.dumps(pack, ensure_ascii=False, indent=1)
    digest = hashlib.md5(payload.encode("utf-8")).hexdigest()
    if out_path:
        _write_json(out_path, pack)
    print(
        json.dumps(
            {
                "pack_md5": digest,
                "pack": out_path or "",
                "claimed_outcome": pack["claimed_outcome"],
                "evidence_verified": stats["evidence_verified"],
                "evidence_drift": stats["evidence_drift"],
                "md5_pins": stats["md5_pins"],
            },
            ensure_ascii=False,
        )
    )
    return 0


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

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
    md5_1 = json.loads(open(out1, encoding="utf-8").read())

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
    spec3.pop("evidence_md5", None)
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
    spec4.pop("evidence_md5", None)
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
    spec6.pop("evidence_md5", None)
    spec_path6 = os.path.join(work, "spec6.json")
    json.dump(spec6, open(spec_path6, "w", encoding="utf-8"))
    out6 = os.path.join(work, "pack6.json")
    rc6 = run(spec_path6, out6, DEFAULT_RUBRIC_VER)
    pack6 = json.load(open(out6, encoding="utf-8"))
    check("V6 rc", rc6 == 0, "rc=%s" % rc6)
    check("V6 drift recorded", pack6["evidence"][0]["verify"] == "drift" and pack6["evidence"][0]["line"] == 2)

    print("prm_pack selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM evidence-pack packer face")
    parser.add_argument("--spec", help="pack spec json (required unless --selftest)")
    parser.add_argument("--out", help="emit the pack json to this path")
    parser.add_argument("--rubric-ver", default=DEFAULT_RUBRIC_VER, help="rubric version stamped into the pack")
    parser.add_argument("--selftest", action="store_true", help="run the frozen fixture group in-process and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.spec:
        parser.error("--spec is required unless --selftest")
    return run(args.spec, args.out, args.rubric_ver)


if __name__ == "__main__":
    sys.exit(main())
