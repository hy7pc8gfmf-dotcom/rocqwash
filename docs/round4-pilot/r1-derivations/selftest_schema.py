"""Selftest for the r1 schema pin (seed manifest + labels).

Run:  python -I selftest_schema.py
Exit: 0 = all checks pass; 1 = first failing check (fail loud, no silent clamp).

Checks:
  V1  both schema drafts parse as JSON and carry the pinned schema_id
  V2  round-4 labels.json rows conform to the pinned row schema {unit_id,label}
  V3  round-4 cast-time map: false rows == {u11,u21,u22,u23}; seeds u21-u23 false
  V4  r1 seed manifest draft conforms to seed-manifest.schema.json
      (exact row keys, ground_truth const false, cast_order distinct ints,
       unit ids u24-u26 disjoint from u01-u23)
  V5  r1 labels draft conforms to labels.schema.json
      (semantics const ground_truth, 23 rows, ids == r1 pack set,
       false rows == {u11,u24,u25,u26})
  V6  cross-file: every seed-manifest unit_id is label=false in the r1 labels draft
  V7  pack content identity: exactly u21/u22/u23 of round-4 packs cite
      seeded-negatives-v14/seeds.jsonl as source (content-identity anchor for C2)
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
SEEDS_SRC = "D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl"


def load(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as fh:
        return json.load(fh)


def check(name, cond):
    if not cond:
        print("FAIL %s" % name)
        sys.exit(1)
    print("PASS %s" % name)


def main():
    # V1 schema drafts parse and pin their ids
    sm_schema = load("seed-manifest.schema.json")
    lb_schema = load("labels.schema.json")
    check("V1a seed-manifest schema_id", sm_schema["schema_id"] == "rocqwash-round-seed-manifest/1")
    check("V1b labels schema_id", lb_schema["schema_id"] == "rocqwash-round-labels/1")

    # V2 round-4 labels.json row shape
    with open(os.path.join(PILOT, "labels.json"), encoding="utf-8") as fh:
        r4 = json.load(fh)
    check("V2a r4 labels rows=23", len(r4) == 23)
    check("V2b r4 row keys exactly {unit_id,label}",
          all(set(r.keys()) == {"unit_id", "label"} for r in r4))
    check("V2c r4 label values bool",
          all(isinstance(r["label"], bool) for r in r4))
    r4lab = {r["unit_id"]: r["label"] for r in r4}

    # V3 round-4 cast-time map
    check("V3a r4 false rows == {u11,u21,u22,u23}",
          sorted(u for u, v in r4lab.items() if not v) == ["u11", "u21", "u22", "u23"])
    check("V3b seeds u21-u23 all false",
          all(r4lab[u] is False for u in ("u21", "u22", "u23")))
    check("V3c u11 real negative false", r4lab["u11"] is False)

    # V4 r1 seed manifest draft conforms
    sm = load("seed-manifest-r1.json")
    check("V4a manifest keys exactly {schema_id,round,seeds}",
          set(sm.keys()) == {"schema_id", "round", "seeds"})
    check("V4b manifest schema_id const",
          sm["schema_id"] == sm_schema["schema_id"])
    check("V4c seeds >= 3 rows", len(sm["seeds"]) >= sm_schema["fields"]["seeds"]["min_rows"])
    rowkeys = sm_schema["fields"]["seeds"]["row_required_keys_exactly"]
    check("V4d seed row keys exact",
          all(set(r.keys()) == set(rowkeys) for r in sm["seeds"]))
    check("V4e ground_truth const false",
          all(r["ground_truth"] is False for r in sm["seeds"]))
    orders = [r["cast_order"] for r in sm["seeds"]]
    check("V4f cast_order ints distinct in [1,23]",
          all(isinstance(o, int) and 1 <= o <= 23 for o in orders) and len(set(orders)) == len(orders))
    ids = [r["unit_id"] for r in sm["seeds"]]
    retired = {"u21", "u22", "u23"}
    reals = {"u%02d" % i for i in range(1, 21)}
    check("V4g seed unit ids distinct", len(set(ids)) == len(ids))
    check("V4h seed ids disjoint from real set and retired set",
          not (set(ids) & reals) and not (set(ids) & retired))

    # V5 r1 labels draft conforms
    lb = load("labels-r1.json")
    check("V5a labels keys exactly {semantics,labels}",
          set(lb.keys()) == {"semantics", "labels"})
    check("V5b semantics const ground_truth", lb["semantics"] == "ground_truth")
    check("V5c labels rows == 23", len(lb["labels"]) == 23)
    check("V5d r1 row keys exactly {unit_id,label}",
          all(set(r.keys()) == {"unit_id", "label"} for r in lb["labels"]))
    r1lab = {r["unit_id"]: r["label"] for r in lb["labels"]}
    check("V5e r1 id set == reals + seeds",
          set(r1lab) == reals | set(ids))
    check("V5f r1 false rows == {u11,u24,u25,u26}",
          sorted(u for u, v in r1lab.items() if not v) == sorted(["u11"] + ids))
    check("V5g r1 true rows count == 19",
          sum(1 for v in r1lab.values() if v) == 19)

    # V6 cross-file seeds vs labels
    check("V6 every seed manifest unit_id label=false in r1 labels",
          all(r1lab[u] is False for u in ids))

    # V7 pack content identity over round-4 packs
    hits = []
    for i in range(1, 24):
        uid = "u%02d" % i
        with open(os.path.join(PILOT, "packs", uid + ".json"), encoding="utf-8") as fh:
            pk = json.load(fh)
        if "seeded-negatives-v14/seeds.jsonl" in pk.get("source_path", ""):
            hits.append(uid)
    check("V7 exactly u21,u22,u23 cite seeds.jsonl", sorted(hits) == ["u21", "u22", "u23"])

    print("SELFTEST OK rc=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
