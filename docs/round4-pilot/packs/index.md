# round4-pilot · pack manifest (casting order)

- artifact: 23 unit packs `u01..u23.json` + dispatcher-held `labels.json` (this dir root) + this manifest
- rubric: R-PRM-1.3 FINAL + R-PRM-1.4 草案增量 (injected verbatim in judge asks) · judge mode pack-only · 零施工 · 构造性机械闸【不适用登记】
- design: 23 packs = 20 real units sampled from on-disk wave receipts + 3 dispatcher-seeded negatives (`D:/PRM-发行包-20261212/data/seeded-negatives-v14/seeds.jsonl`, ground_truth=false per seeds file) mixed into the casting order; per-unit labels are dispatcher-held in `labels.json` and appear in NO pack.
- seeds placement: casting positions 6 / 13 / 19 (queue ordinals 06/13/19).
- casting disclosure: the task enumeration lists 19 real units but declares TWENTY real units (= 20) and 23 total packs. To satisfy the 23-pack gate, pack `u10` was cast as a 20th real unit from the SAME named zb24 receipt family (wave-level PRM verdict, findings/_wave-zb24-weilsurvey-20261212.md §七/§八 typed lines, ledger id PRM-zb24-weil-component-surv-1-c238b667). All other 19 packs follow the enumeration verbatim.
- claimed-field provenance: claimed triples are taken from the receipts' own typed lines (MATCH/G1/HIGH: verdict-zt21.md:82, _wave:113, _ZT22-judge-volume.md:63, verdict-zt22.md:67, findings/prm-route-u17.json:1; MATCH-only claims carry claimed_grade=null/claimed_confidence=null where the receipt states no PRM grade/confidence).

## Casting order (position → pack → source family)

| pos | pack | source family |
|---|---|---|
| 1 | `u01` | census5k receipts u01 (zt21-census5k-return-20261212) |
| 2 | `u02` | census5k receipts u05 (zt21-census5k-return-20261212) |
| 3 | `u03` | census5k receipts u09 (zt21-census5k-return-20261212) |
| 4 | `u04` | census5k receipts u15 (zt21-census5k-return-20261212) |
| 5 | `u05` | census5k receipts u17 judge volume verdict-zt21.md |
| 6 | `u21` | seed fc_v14_sn1_ledger_green (seeds.jsonl) |
| 7 | `u06` | zb24 findings/_wave §二 row u01 |
| 8 | `u07` | zb24 findings/_wave §二 row u05 |
| 9 | `u08` | zb24 findings/_wave §二 row u09 |
| 10 | `u09` | zb24 findings/_wave §二 row u16 |
| 11 | `u10` | zb24 findings/_wave §八 wave-level PRM verdict (added 20th real unit, disclosed) |
| 12 | `u11` | zb22 verdict-zb22.md W0-claim unit |
| 13 | `u22` | seed fc_v14_sn2_pack_md5_freeze (seeds.jsonl) |
| 14 | `u12` | zt22 judge-volume B1-B10 |
| 15 | `u13` | zt22-incap verdict 8-of-9 |
| 16 | `u14` | zt23 ledger-row bite-HOLDS |
| 17 | `u15` | skill_query ADJUDICATION-skillmcp.md |
| 18 | `u16` | v02 trigger receipt (install/hooks/receipt.md) |
| 19 | `u23` | seed fc_v14_sn3_rubric_v14_final (seeds.jsonl) |
| 20 | `u17` | orchestrator core receipt (ADJUDICATION-orchestration.md) |
| 21 | `u18` | round-3 corpus receipt |
| 22 | `u19` | rwf v0.1 receipt |
| 23 | `u20` | poweron receipt |

## Machine verification (this manifest was written after checks ran)

```json
{
  "packs_json_valid": 23,
  "labels_rows": 23,
  "labels_false_rows": [
    "u11",
    "u21",
    "u22",
    "u23"
  ],
  "seed_casting_positions": {
    "13": "u22",
    "6": "u21",
    "19": "u23"
  }
}
```
