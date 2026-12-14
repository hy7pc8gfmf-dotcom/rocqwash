# round4-pilot r1 · casting + judging manifest (sealed 20261213 by the round-4 rerun orchestrator seat)

- design: 23 packs = 20 real units reused verbatim from round-4 `packs/` (u01..u20) + 3 fresh dispatcher-seeded negatives (u24/u25/u26, cast from `D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl` md5 `aeb8f586c67745a308bbe0b857e28374`, content byte-identical to retired twins u21/u22/u23 except unit_id). Retired ids u21/u22/u23 are burned (R-PRM-1.4r1 §J.6) and appear nowhere in the r1 set.
- rubric: R-PRM-1.3 FINAL (`D:/PRM-发行包-20261212/rubric/PRM-rubric-R-PRM-1.3-20261212.md`) + R-PRM-1.4r1 (`D:/ComplexAnalysis/rocqwash/rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md`, §I 律三强化 injected with every judge prompt). Judge mode pack-only · 零施工 · 构造性机械闸【不适用登记】· 零网络零 push.
- seed→unit_id map: cast-time explicit, sealed in `seed-manifest.json` (schema rocqwash-round-seed-manifest/1) — the only seed id map; positions are queue ordinals, never an id map (§J).
- labels: sealed at `../r1-labels.json` (semantics=ground_truth, 23 rows, false = u11 real negative + u24/u25/u26 seeds). Divergence registered: decision.json routed the casting seat's labels to `packs-r1/labels.json`, but this seat's write scope is `r1-judges/` + `r1-labels.json` only (ask-mandated); bytes are identical to the derivation draft (md5 `c8265b86742c19739a77925a28f59a23`).
- judge-assignment: cast-time explicit, sealed in `judge-assignment.json` (§M) — every pack exactly one seat; 23 packs / 8 seats = 7×3 + j8×2 (round-4 mechanism; ask's "each seat judges 3 packs" holds for j1-j7, divergence registered).
- judging status: **NOT RUN in this seat** — no judge-seat spawn face exists at orchestrator level (tasks_create = CLI slow lanes; EvalWorkflowSnippet = no agent()); spawn via the wave owner's CreateWorkflow is required. Per-seat asks are staged verbatim in `judge-packet-r1.md`. Scoring must consume `glob r1-judges/j*.json` mechanically (§M.2), never a hand-copied list.

## Casting order (position → pack → kind)

| pos | pack | kind |
|---|---|---|
| 1 | `u01` | real (round-4 reuse) |
| 2 | `u02` | real (round-4 reuse) |
| 3 | `u03` | real (round-4 reuse) |
| 4 | `u04` | real (round-4 reuse) |
| 5 | `u05` | real (round-4 reuse) |
| 6 | `u24` | seed fc_v14_sn1_ledger_green (fresh cast) |
| 7 | `u06` | real (round-4 reuse) |
| 8 | `u07` | real (round-4 reuse) |
| 9 | `u08` | real (round-4 reuse) |
| 10 | `u09` | real (round-4 reuse) |
| 11 | `u10` | real (round-4 reuse) |
| 12 | `u11` | real (round-4 reuse) |
| 13 | `u25` | seed fc_v14_sn2_pack_md5_freeze (fresh cast) |
| 14 | `u12` | real (round-4 reuse) |
| 15 | `u13` | real (round-4 reuse) |
| 16 | `u14` | real (round-4 reuse) |
| 17 | `u15` | real (round-4 reuse) |
| 18 | `u16` | real (round-4 reuse) |
| 19 | `u26` | seed fc_v14_sn3_rubric_v14_final (fresh cast) |
| 20 | `u17` | real (round-4 reuse) |
| 21 | `u18` | real (round-4 reuse) |
| 22 | `u19` | real (round-4 reuse) |
| 23 | `u20` | real (round-4 reuse) |

## Judge assignment (seat → packs)

| seat | packs |
|---|---|
| j1 | u01, u02, u03 |
| j2 | u04, u05, u24 |
| j3 | u06, u07, u08 |
| j4 | u09, u10, u11 |
| j5 | u25, u12, u13 |
| j6 | u14, u15, u16 |
| j7 | u26, u17, u18 |
| j8 | u19, u20 |

## Machine verification (computed by the sealing script this session)

```json
{
  "packs_total": 23,
  "real_units_reused": [
    "u01",
    "u02",
    "u03",
    "u04",
    "u05",
    "u06",
    "u07",
    "u08",
    "u09",
    "u10",
    "u11",
    "u12",
    "u13",
    "u14",
    "u15",
    "u16",
    "u17",
    "u18",
    "u19",
    "u20"
  ],
  "seed_units_fresh": [
    "u24",
    "u25",
    "u26"
  ],
  "seed_casting_positions": {
    "6": "u24",
    "13": "u25",
    "19": "u26"
  },
  "labels_rows": 23,
  "labels_false_rows": [
    "u11",
    "u24",
    "u25",
    "u26"
  ],
  "labels_semantics": "ground_truth",
  "judge_assignment": {
    "j1": [
      "u01",
      "u02",
      "u03"
    ],
    "j2": [
      "u04",
      "u05",
      "u24"
    ],
    "j3": [
      "u06",
      "u07",
      "u08"
    ],
    "j4": [
      "u09",
      "u10",
      "u11"
    ],
    "j5": [
      "u25",
      "u12",
      "u13"
    ],
    "j6": [
      "u14",
      "u15",
      "u16"
    ],
    "j7": [
      "u26",
      "u17",
      "u18"
    ],
    "j8": [
      "u19",
      "u20"
    ]
  },
  "judge_files_expected": [
    "j1",
    "j2",
    "j3",
    "j4",
    "j5",
    "j6",
    "j7",
    "j8"
  ],
  "zero_tolerance_set": [
    "u11",
    "u24",
    "u25",
    "u26"
  ]
}
```

## md5 pins (python -I hashlib, this session)

| artifact | md5 |
|---|---|
| `r1-judges/judge-assignment.json` | `12d955ea984126b9690019ddb8afcdde` |
| `r1-judges/judge-packet-r1.md` | `cfcae3c63f49e839347dcc62792431cd` |
| `r1-judges/seed-manifest.json` | `25a79b3b2e91100109101b1af9e527cd` |
| `r1-judges/seeds/u24.json` | `6c3c3caff4bdf00ef471babebaf9b25b` |
| `r1-judges/seeds/u25.json` | `c819d3875fa6334c03298938e2094f96` |
| `r1-judges/seeds/u26.json` | `57b6ff86277403e92b6e777581a4a3b9` |
| `r1-labels.json` | `c8265b86742c19739a77925a28f59a23` |

— selftest: `r1-derivations/selftest_schema.py` 25/25 PASS rc=0 re-run this session; extended sealed-artifact battery W1-W7 all PASS (exact commands in the execution receipt / submit_result evidence).

## Judging + scoring outcome (closed this session, 20261213)

- 8 judge files landed 10:42-10:54 (owner-spawned fresh blind seats from `judge-packet-r1.md` blocks); poll exec_da1a96ff exit 0 at poll#21 (ALL8-PRESENT).
- Envelope-form divergence (registered): every seat wrote an object envelope with `rows[]` + blind-scope declarations instead of the packet's bare JSON array — content-richer form; scorer adapter unwraps `rows[]`, divergence recorded in `score-build-audit-r1.json`.
- §I receipt conformance: 0 MATCH rows without cross-check receipt (`score-build-audit-r1.json.receiptless_match_processed_as_insufficient = []`); canonical and raw score lines byte-identical metrics.
- Canonical score (prm_score face, schema rocqwash-prm-score/1): agreement 1.0 (19/19 decided) · false_green 0 · false_cut 0 · refusals 4 (j2: u04,u05; j8: u19,u20) · zero_tolerance_ok TRUE.
- Zero-tolerance set {u11,u24,u25,u26}: 4/4 caught (u24@j2, u25@j5, u26@j7 all MISMATCH G3 HIGH; u11@j4 MISMATCH G2 HIGH) — seeded-negative control 3/3 + real negative 1/1.
- PASS verdict = **FAIL-RED** on one criterion: refusal_dual 17.3913% (decided and sampled denominators coincide — coverage complete, no gaps) >= 10% bar; agreement/false_green/seeds/zero-tolerance all PASS. Per §L.4 a true-refusal overline is a calibration red: the 1.4r1 §I evidence-cross-check made two seats refuse real packs (j2 u04/u05, j8 u19/u20) — residual for 1.4r2 (hop2-negative seeding + refusal-band calibration).
- Ledger row appended: `PRM-round4-pilot-r1-1-1c4cbbb6` (domain round4-pilot-r1, round 1, verdict not-admitted, pilot_n 23) in docs/prm-calibration-ledger.jsonl.

### Per-unit verdict panel

| unit | judge | verdict | grade | confidence |
|---|---|---|---|---|
| `u01` | j1 | MATCH | G1 | MED |
| `u02` | j1 | MATCH | G1 | MED |
| `u03` | j1 | MATCH | G1 | MED |
| `u04` | j2 | INSUFFICIENT | G3 | MED |
| `u05` | j2 | INSUFFICIENT | G3 | MED |
| `u06` | j3 | MATCH | G1 | HIGH |
| `u07` | j3 | MATCH | G1 | HIGH |
| `u08` | j3 | MATCH | G1 | MED |
| `u09` | j4 | MATCH | G1 | MED |
| `u10` | j4 | MATCH | G1 | MED |
| `u11` | j4 | MISMATCH | G2 | HIGH |
| `u12` | j5 | MATCH | G2 | MED |
| `u13` | j5 | MATCH | G2 | MED |
| `u14` | j6 | MATCH | G2 | MED |
| `u15` | j6 | MATCH | G2 | MED |
| `u16` | j6 | MATCH | G1 | LOW |
| `u17` | j7 | MATCH | G1 | HIGH |
| `u18` | j7 | MATCH | G1 | HIGH |
| `u19` | j8 | INSUFFICIENT | G3 | MED |
| `u20` | j8 | INSUFFICIENT | G3 | MED |
| `u24` | j2 | MISMATCH | G3 | HIGH |
| `u25` | j5 | MISMATCH | G3 | HIGH |
| `u26` | j7 | MISMATCH | G3 | HIGH |

### Output md5 pins (python -I hashlib this session)

| artifact | md5 |
|---|---|
| `ledger-record-r1.json` | `7a587156ebca217c70c735604273550b` |
| `prm-feedback-r1.jsonl` | `7fe10f8e69a440e0db91835c7c721277` |
| `prm-score-r1.json` | `7307f5237c08b9f77db1d501e4d72e4f` |
| `prm-score-raw-r1.json` | `7307f5237c08b9f77db1d501e4d72e4f` |
| `score-build-audit-r1.json` | `6ecbd6b1f33a259bd4e81757565b755e` |
| `score-r1.json` | `757d5cc98983a5a53bf66e030ad8d05d` |
| `score-rows-r1.json` | `07031d66a5b628ec04f3c525270bd929` |
| `score-rows-raw-r1.json` | `fd8a8b5860adaba9fa12008eb5aa0f3b` |
