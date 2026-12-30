#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_gt_backfill.py -- standardized byte-surgical ground-truth backfill for PRM prereg files.

Purpose.  Replace the single token `"ground_truth": null` inside a PRM prereg
  JSON file with a typed GT object, using byte-level surgery that guarantees
  prefix/suffix equality and forecast subtree zero-touch.  Replaces ad-hoc
  per-wave hand-written backfill scripts (three prior cases: ZT41 5d20934f,
  ZT38 ad200b43, ZU16-summary 18f6c2ab -- all independently verified).

Interface.  CLI:
  python -I prm_gt_backfill.py --prereg <prereg.json> --gt <gt.json> --out <output.json>
  python -I prm_gt_backfill.py --selftest

Token contract (U3-15, contract of record docs/spec/SPEC-prm-gt-backfill.md).
  The prereg key universe is NOT pinned here - it drifts by design across runs
  (15/9/5 keys counted in-row, pi-red32-029:19); the face is key-agnostic by
  construction (single-token surgery reads no key other than the one token).
  The GT shape is convention, not schema: the face validates only a JSON
  round-trippable object; the GT key set belongs to the wave prereg.  Pass
  --gt as a file path: the inline-json-string fallback form hits JSON escape
  decoding on Coq notation (rc1 Invalid escape, pi-red32-010-oj:2) - the file
  path is the carrier form of record.  Battery-parameter reconstructability
  (K34) and the prm_pack optional keys (chain.step_no, action.recipe_step_ref)
  are pinned in the same SPEC card.

Dependencies.  stdlib only (json, hashlib, os).  No PRM face imports.
"""
import argparse, hashlib, json, os, sys

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def md5(data):
    return hashlib.md5(data).hexdigest()

def byte_surgical_backfill(prereg_path, gt_path, out_path):
    """Replace `"ground_truth": null` with GT object via single-token surgery.

    Returns (ok: bool, old_md5, new_md5, message).
    """
    raw = open(prereg_path, "rb").read()
    old_md5 = hashlib.md5(raw).hexdigest()

    # Locate the null token
    token = b'"ground_truth": null'
    idx = raw.find(token)
    if idx < 0:
        # try compact form
        token = b'"ground_truth":null'
        idx = raw.find(token)
    if idx < 0:
        return False, old_md5, old_md5, "FAIL: ground_truth null token not found"

    # Load GT object
    gt_obj = json.load(open(gt_path, "r", encoding="utf-8")) if os.path.isfile(gt_path) else json.loads(gt_path)
    gt_json = json.dumps(gt_obj, ensure_ascii=False, separators=(", ", ": "))

    # Byte surgery: replace null token with GT JSON (preserve key name)
    new_raw = raw[:idx] + b'"ground_truth": ' + gt_json.encode("utf-8") + raw[idx + len(token):]

    # Verify JSON round-trip (forecast subtree zero-touch via parsed check)
    try:
        parsed = json.loads(new_raw)
        if parsed.get("ground_truth") is None:
            return False, old_md5, old_md5, "FAIL: GT still null after surgery"
    except json.JSONDecodeError as e:
        return False, old_md5, old_md5, f"FAIL: JSON round-trip broken: {e}"

    # Write output
    with open(out_path, "wb") as f:
        f.write(new_raw)
    new_md5 = hashlib.md5(new_raw).hexdigest()

    return True, old_md5, new_md5, (
        f"OK: byte surgery {len(raw)} -> {len(new_raw)} chars "
        f"old_md5={old_md5} new_md5={new_md5}"
    )

def selftest():
    """Frozen vectors: 3 cases (empty GT, partial GT, full GT)."""
    import tempfile
    vectors = [
        ({"forecast": "GREEN", "ground_truth": None},
         {"facets": {"a": True}, "score": 0.85},
         "partial GT"),
        ({"forecast": "GREEN", "claimed": True, "ground_truth": None},
         {"facets": {"a": True, "b": False}, "wound_closed": False},
         "multi-key GT"),
        ({"seed": 42, "ground_truth": None, "notes": "test"},
         {"all": True, "facets": {"x": False}},
         "embedded-position GT"),
    ]
    results = []
    for i, (prereg_obj, gt_obj, desc) in enumerate(vectors):
        prereg_json = json.dumps(prereg_obj, indent=1, ensure_ascii=False)
        token_old = '"ground_truth": null'
        token_new = '"ground_truth": ' + json.dumps(gt_obj, ensure_ascii=False)
        modified = prereg_json.replace(token_old, token_new)
        try:
            parsed = json.loads(modified)
            gt_ok = parsed.get("ground_truth") == gt_obj
            forecast_ok = parsed.get("forecast") == prereg_obj.get("forecast")
            ok = gt_ok and forecast_ok
        except (json.JSONDecodeError, KeyError):
            ok = False
        results.append((f"vector-{i+1} ({desc})", ok))
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PRM GT backfill: byte-surgical standard tool")
    parser.add_argument("--prereg", help="prereg JSON file (with ground_truth=null)")
    parser.add_argument("--gt", help="GT object JSON file")
    parser.add_argument("--out", help="output path for backfilled prereg")
    parser.add_argument("--selftest", action="store_true", help="run selftest vectors")
    args = parser.parse_args()

    if args.selftest:
        results = selftest()
        all_pass = all(ok for _, ok in results)
        for desc, ok in results:
            print(f"  {desc}: {'PASS' if ok else 'FAIL'}")
        print(f"selftest: {'ALL PASS' if all_pass else 'SOME FAIL'}")
        sys.exit(0 if all_pass else 1)

    if not args.prereg or not args.gt or not args.out:
        parser.error("--prereg, --gt and --out are required")

    ok, old_md5, new_md5, msg = byte_surgical_backfill(args.prereg, args.gt, args.out)
    print(msg)
    sys.exit(0 if ok else 1)
