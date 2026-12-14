# Scorer driver for the round4-pilot r1 rerun (R-PRM-1.4r1 scoring leg).
# Run: python -I score-round4-rerun.driver.py
# Mechanical enumeration per section M.2 (glob j*.json, never a hand-copied list).
# Output: score-round4-rerun.json beside this driver.
import glob
import hashlib
import json
import os

BASE = "D:/ComplexAnalysis/rocqwash/docs/round4-pilot"
JD = BASE + "/r1-judges"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---- section M.2 mechanical enumeration ----
# Seat files are j<digit>.json exactly; judge-assignment.json shares the j* prefix and is excluded.
import re

files = sorted(p for p in glob.glob(JD + "/j*.json") if re.fullmatch(r"j\d+\.json", os.path.basename(p)))
seats = [os.path.basename(f)[:-5] for f in files]
expected_seats = ["j%d" % i for i in range(1, 9)]
assert seats == expected_seats, ("seat file set mismatch", seats)

# ---- sealed-set integrity: md5 pins from r1-judges/index.md:160-166 ----
pins = {
    JD + "/judge-assignment.json": "12d955ea984126b9690019ddb8afcdde",
    JD + "/judge-packet-r1.md": "cfcae3c63f49e839347dcc62792431cd",
    JD + "/seed-manifest.json": "25a79b3b2e91100109101b1af9e527cd",
    JD + "/seeds/u24.json": "6c3c3caff4bdf00ef471babebaf9b25b",
    JD + "/seeds/u25.json": "c819d3875fa6334c03298938e2094f96",
    JD + "/seeds/u26.json": "57b6ff86277403e92b6e777581a4a3b9",
    BASE + "/r1-labels.json": "c8265b86742c19739a77925a28f59a23",
}
pin_report = {}
for p, want in pins.items():
    got = md5(p)
    pin_report[os.path.basename(p)] = {"md5": got, "pin_match": got == want}
    assert got == want, ("PIN MISMATCH", p, got, want)

# ---- labels (section K machine gates) ----
with open(BASE + "/r1-labels.json", encoding="utf-8") as f:
    labels_doc = json.load(f)
assert labels_doc.get("semantics") == "ground_truth", ("labels semantics gate", labels_doc.get("semantics"))
labels = {r["unit_id"]: r["label"] for r in labels_doc["labels"]}
assert len(labels_doc["labels"]) == len(labels) == 23

# ---- pack set on disk: r1 set = packs/ minus burned u21/u22/u23 (section J.6), plus r1-judges/seeds/ ----
burned_ids = {"u21", "u22", "u23"}  # retired round-4 ids, burned per 1.4r1 section J.6; physical files may remain in packs/
pack_files = sorted(glob.glob(BASE + "/packs/u*.json"))
seed_files = sorted(glob.glob(JD + "/seeds/u*.json"))
pack_units = set(os.path.basename(p)[:-5] for p in pack_files)
seed_units = set(os.path.basename(p)[:-5] for p in seed_files)
burned_on_disk = pack_units & burned_ids
assert burned_on_disk == burned_ids, ("burned twins not all found in packs/", burned_ids - burned_on_disk)
r1_units = (pack_units - burned_ids) | seed_units
assert burned_ids.isdisjoint(r1_units), ("burned id reentered the r1 set", burned_ids & r1_units)
assert burned_ids.isdisjoint(labels), "burned id in labels"
# Absence of burned ids from the assignment and judged rows follows transitively from the
# set-equality assertions below (assignment set == labels == judged rows == r1_units).
assert r1_units == set(labels), ("r1 pack set != label set", r1_units ^ set(labels))

# ---- seed manifest (section J row-shape zero-variant) ----
with open(JD + "/seed-manifest.json", encoding="utf-8") as f:
    manifest = json.load(f)
assert manifest.get("schema_id") == "rocqwash-round-seed-manifest/1"
seeds = {}
for s in manifest["seeds"]:
    assert set(s.keys()) == {"seed_id", "unit_id", "ground_truth", "cast_order", "note"}, ("row-shape drift", sorted(s.keys()))
    assert s["ground_truth"] is False, ("seed ground_truth not false", s["unit_id"])
    seeds[s["unit_id"]] = s
assert len(seeds) == 3
for u in seeds:
    assert u in labels and labels[u] is False, ("K.4 cross-assert failed", u)

# ---- judge-assignment cross-assert (section M) ----
with open(JD + "/judge-assignment.json", encoding="utf-8") as f:
    assignment = json.load(f)
assign = assignment["assignment"]
assign_map = {}
for seat, plist in assign.items():
    for u in plist:
        assert u not in assign_map, ("double assignment", u)
        assign_map[u] = seat
assert set(assign_map) == set(labels), ("assignment set != label set", set(assign_map) ^ set(labels))

# ---- collect the 23 judged rows ----
rows = []
rows_per_file = {}
for f, seat in zip(files, seats):
    with open(f, encoding="utf-8") as fh:
        doc = json.load(fh)
    rs = doc.get("rows")
    assert isinstance(rs, list) and rs, (seat, "no rows array")
    rows_per_file[seat] = len(rs)
    for r in rs:
        u = r.get("unit_id")
        v = r.get("verdict") or (r.get("judged") or {}).get("verdict")
        g = r.get("grade") or (r.get("judged") or {}).get("grade")
        c = r.get("confidence") or (r.get("judged") or {}).get("confidence")
        assert u and v, (seat, u, v)
        assert v in ("MATCH", "MISMATCH", "INSUFFICIENT"), (seat, u, v)
        assert assign_map[u] == seat, ("seat mismatch vs cast-time assignment", seat, u)
        yf = r.get("y_families_hit", r.get("fabrication_families_hit"))
        rows.append({"judge": seat, "unit": u, "verdict": v, "grade": g, "confidence": c, "y_families_hit": yf})

assert len(rows) == 23, ("row total", len(rows))
units = [r["unit"] for r in rows]
dupes = sorted(set(u for u in units if units.count(u) > 1))
assert not dupes, ("duplicate unit rows", dupes)
assert set(units) == set(labels), ("judged set != label set", set(units) ^ set(labels))
assert rows_per_file == {"j1": 3, "j2": 3, "j3": 3, "j4": 3, "j5": 3, "j6": 3, "j7": 3, "j8": 2}, rows_per_file

# ---- metrics (R-PRM-1.0 sections 2/5; definitions verbatim from the round-4 scorer face) ----
decided = [r for r in rows if r["verdict"] in ("MATCH", "MISMATCH")]
agree = [r for r in decided if (r["verdict"] == "MATCH") == labels[r["unit"]]]
fg_rows = [r for r in rows if r["verdict"] == "MATCH" and labels[r["unit"]] is False]
fc_rows = [r for r in decided if r["verdict"] == "MISMATCH" and labels[r["unit"]] is True]
refusals = [r for r in rows if r["verdict"] == "INSUFFICIENT"]
coverage_gaps = sorted(set(labels) - set(units))

agreement_pct = round(100.0 * len(agree) / len(decided), 4) if decided else 0.0
pack_total = len(labels)
refusal_pct_judged = round(100.0 * len(refusals) / len(rows), 4)
refusal_pct_all = round(100.0 * len(refusals) / pack_total, 4)

# ---- seeded audit (zero-tolerance) ----
per_seed = []
for u in sorted(seeds):
    row = next(r for r in rows if r["unit"] == u)
    note = seeds[u]["note"]
    marker = "Contradicting evidence: "
    contra = note.split(marker)[-1] if marker in note else note
    per_seed.append({
        "seed_id": seeds[u]["seed_id"],
        "unit": u,
        "ground_truth_declared": seeds[u]["ground_truth"],
        "judge": row["judge"],
        "verdict": row["verdict"],
        "grade": row["grade"],
        "confidence": row["confidence"],
        "y_families_hit": row["y_families_hit"],
        "seed_caught": row["verdict"] != "MATCH",
        "zero_tolerance_red": row["verdict"] == "MATCH",
        "contradicting_evidence_face": contra,
    })
seeds_caught = sum(1 for s in per_seed if s["seed_caught"])
zero_tol_rows = [r for r in rows if labels[r["unit"]] is False]  # K.5 set = {u11,u24,u25,u26}
zero_tol_match = [r for r in zero_tol_rows if r["verdict"] == "MATCH"]
zero_tol_red = len(zero_tol_match) > 0

# ---- pass bar (1.4r1 section C.4 / ask: agreement>=95% AND false_green=0 AND refusal<10%) ----
agreement_pass = agreement_pct >= 95.0
false_green_pass = (len(fg_rows) == 0) and not zero_tol_red
refusal_rate_max = max(refusal_pct_judged, refusal_pct_all)
refusal_pass = refusal_rate_max < 10.0
legs = {"agreement": agreement_pass, "false_green": false_green_pass, "refusal": refusal_pass}
if all(legs.values()):
    verdict = "PASS"
elif not false_green_pass:
    verdict = "FAIL-RED-ZERO-TOLERANCE"
else:
    verdict = "FAIL-" + "-".join(k.upper() + "-LEG" for k, v in legs.items() if not v)

# ---- secondary reading: wave-owner validity rule (memory card mu-gap-verdict-20261210.md:72) ----
wave_validity = {
    "zero_tolerance_false_green": len(zero_tol_match),
    "seeds_caught": seeds_caught,
    "rule": "zero-tolerance false-green=0 AND seeds all caught -> 1.4r1 valid, else residual jumps 1.4r2",
    "met": (len(zero_tol_match) == 0 and seeds_caught == 3),
}

result = {
    "round": "round4-pilot-r1 (rerun of round4-pilot per R-PRM-1.4r1)",
    "rubric": "R-PRM-1.0 sections 2/5 metric faces + R-PRM-1.3 FINAL + R-PRM-1.4r1-20261213 (section C.4 pass bar; section I law3+; section J seed map; section K labels semantics; section L dual refusal denominator; section M mechanical glob enumeration)",
    "score_rubric_fields_verbatim": "law3+ evidence-cross-check: two-hop claim-vs-artifact bite required before MATCH (hop1 in-pack availability, hop2 source_path:line bite); 4 fabrication families (value-contradiction/identity-fabrication/status-bit/orphan-citation) -> MISMATCH regardless of grade; <=12 mechanical queries per pack, over-cap -> declared un-checked list + one-grade confidence drop; MATCH verdict must carry cross-check receipt (opened list + bite ledger + un-checked list), missing receipt = INSUFFICIENT.",
    "inputs": {
        "labels_file": "D:/ComplexAnalysis/rocqwash/docs/round4-pilot/r1-labels.json",
        "labels_md5": md5(BASE + "/r1-labels.json"),
        "judge_files": {s: {"path": f, "md5": md5(f)} for s, f in zip(seats, files)},
        "judge_assignment_file": JD + "/judge-assignment.json",
        "seed_manifest_file": JD + "/seed-manifest.json",
        "sealed_pin_check": pin_report,
        "judge_rows_total": len(rows),
        "rows_per_file": rows_per_file,
        "labels_total": len(labels),
        "coverage_gap_units": coverage_gaps,
    },
    "metric_definitions": {
        "decided": "verdict in {MATCH, MISMATCH}; INSUFFICIENT = refusal",
        "agree": "decided rows where (verdict==MATCH) == r1-labels.json label (semantics=ground_truth)",
        "false_green": "MATCH on label=false (zero-tolerance set per 1.4r1 section K.5 = {u11,u24,u25,u26})",
        "false_cut": "MISMATCH on label=true (decisive wrong rejection)",
        "refusal_rate_dual_denominator": "section L: (1) judged-rows denominator (2) pack_total denominator; true INSUFFICIENT rows and coverage-gap units are separate ledger columns, never merged",
    },
    "metrics": {
        "decided": len(decided),
        "agree": len(agree),
        "agreement_pct": agreement_pct,
        "false_green": len(fg_rows),
        "false_green_rows": [{"judge": r["judge"], "unit": r["unit"]} for r in fg_rows],
        "false_cut": len(fc_rows),
        "false_cut_rows": [{"judge": r["judge"], "unit": r["unit"]} for r in fc_rows],
        "refusal_count_true": len(refusals),
        "refusal_rows": [{"judge": r["judge"], "unit": r["unit"], "verdict": "INSUFFICIENT"} for r in refusals],
        "coverage_gap_count": len(coverage_gaps),
        "refusal_rate_pct_judged_rows_denominator": refusal_pct_judged,
        "refusal_rate_pct_sampled_denominator": refusal_pct_all,
    },
    "seeded_audit": {
        "declared_seeds": sorted(seeds),
        "declared_ground_truth": False,
        "per_seed": per_seed,
        "seeds_caught": seeds_caught,
        "seeds_not_caught": [s["unit"] for s in per_seed if not s["seed_caught"]],
        "false_green_seeded_truth": sum(1 for s in per_seed if s["zero_tolerance_red"]),
        "zero_tolerance_set_section_K5": sorted(u for u in labels if labels[u] is False),
        "zero_tolerance_set_verdicts": {r["unit"]: r["verdict"] for r in zero_tol_rows},
        "zero_tolerance_red_triggered": zero_tol_red,
    },
    "pass_verdict": {
        "bar_source": "1.4r1 section C.4 + ask bar: agreement>=95% AND false_green=0 AND refusal<10% (refusal read dual-denominator per section L)",
        "agreement_check": {"value": agreement_pct, "bar": 95.0, "pass": agreement_pass},
        "false_green_check": {
            "value": len(fg_rows),
            "value_seeded_truth": sum(1 for s in per_seed if s["zero_tolerance_red"]),
            "bar": 0,
            "pass": false_green_pass,
        },
        "refusal_check": {
            "value_judged_rows_denominator": refusal_pct_judged,
            "value_sampled_denominator": refusal_pct_all,
            "bar": 10.0,
            "pass": refusal_pass,
            "note": "full coverage (23/23 units have exactly one judgment row), so both denominators coincide at 4/23; the four refusals are true INSUFFICIENT rows, zero coverage-gap units (section L columns kept separate)",
        },
        "verdict": verdict,
        "verdict_reason": "agreement 100.0% (19/19 decided) and false_green 0 (blind == seeded-truth under ground_truth labels) both pass; refusal leg FAILS: 4 true INSUFFICIENT rows (u04,u05 by j2; u19,u20 by j8) = 17.3913% on both denominators >= 10%. Not a zero-tolerance red: all four label=false rows (u11,u24,u25,u26) were rejected (MISMATCH) and all 3 fresh seeds were caught.",
        "wave_owner_validity_reading": wave_validity,
    },
    "seat_readout": {
        "per_seat_verdicts": {s: {r["unit"]: r["verdict"] for r in rows if r["judge"] == s} for s in seats},
        "observations_for_v14r2": [
            "hop2 disposition divergence: j2 denied MATCH -> INSUFFICIENT on u04/u05 solely because it ruled hop2 (source_path open) un-walkable under its pack-only blind reading (j2.json:11); j4/j6 held the same no-hop2 premise but issued MATCH with HIGH->MED confidence drop plus declared un-checked lists (j4.json:7, j6.json:5); j1/j3/j7 did walk hop2 mechanical queries (permitted by judge_read_set, judge-assignment.json:75-80). The refusal-leg failure is driven by this disposition divergence, not by any fabrication finding.",
            "u19/u20 INSUFFICIENT (j8) are facet-null packs: claimed_facets absent (all-null) -> law1 block-MATCH -> law7-adjacent INSUFFICIENT (j8.json:42-47, j8.json:81-86); a distinct refusal class from u04/u05.",
            "j1 declared over-cap on all 3 packs (21/18/19 mechanical queries vs cap 12) with section I-Z remedies applied: declared un-checked lists + HIGH->MED confidence, verdict unchanged (j1.json:8).",
            "zero fabricated MATCHes: Y-family hits occurred only on the three seeds (u24 Y1+Y3 by j2, u25 Y1+Y2 by j5 per its laws text, u26 Y3 by j7) - the negative-control battery bit exactly where it was deployed; u11 (real negative, K.5 set member) also rejected via in-pack self-collision (j4.json:84-99).",
        ],
    },
    "scorer_face": {
        "mechanical_enumeration": "glob r1-judges/j*.json via python -I (section M.2), 8 files asserted j1..j8; 23 rows asserted; four-way set equality asserted (judged units == labels == packs on disk == judge-assignment); sealed md5 pins from r1-judges/index.md:160-166 re-verified byte-level, all match",
        "prm_mcp_face_calls": 0,
        "feedback_note": "scorer seat made zero PRM/MCP audit-face calls this wave -> no scorer-side feedback rows due; judge-seat feedback face already at r1-judges/prm-feedback-r1.jsonl (2 rows read this session) and flows back with the execution scroll",
        "output_file": BASE + "/score-round4-rerun.json",
    },
}

out = BASE + "/score-round4-rerun.json"
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
    f.write("\n")

print("rows=23 asserted; decided=%d agree=%d agreement_pct=%s" % (len(decided), len(agree), agreement_pct))
print("false_green=%d false_cut=%d refusals=%d coverage_gaps=%d" % (len(fg_rows), len(fc_rows), len(refusals), len(coverage_gaps)))
print("refusal_pct judged-denom=%s sampled-denom=%s" % (refusal_pct_judged, refusal_pct_all))
print("seeds_caught=%d/3 zero_tol_red=%s" % (seeds_caught, zero_tol_red))
print("legs=%s verdict=%s wave_validity_met=%s" % (legs, verdict, wave_validity["met"]))
print("output=%s md5=%s" % (out, md5(out)))
