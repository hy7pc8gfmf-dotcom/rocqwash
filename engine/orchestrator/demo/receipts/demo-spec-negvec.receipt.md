# orchestrated run receipt -- demo-spec-negvec

VERDICT=GREEN

## 1. Intake

- block: task-intake-zeroth-step/1 status=GREEN ledger_row_id=demo-spec-negvec (disposition skipped-settled)
- index_ref: {'path': 'D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/index.json', 'schema_verbatim': 'cw.techdoc-vault-index/2.1', 'built_at_verbatim': '2026-12-12 16:46:40', 'records_loaded': 272, 'records_declared': 272}

## 2. Plan and validation

- plan: D:\ComplexAnalysis\rocqwash\engine\orchestrator\demo\plans\demo-spec-negvec.plan.json (sha256 ee62afcdc10bf1b01316c7853b75a1ad40dcc2a1b2ed687d64b2b3d6d3a555c7)
- class: covered
- gate 1 (rwf_spec validate, subprocess python -I): rc=0
- gate 2 (atom-reference checker): green; cites {"route-and-execute": ["x3-r05"]}
- matched atoms: x3-r05

## 3. Seat packets

- spawn driver engine/carriers/zcode_bridge.py: deployed
- spawn: wrapper rendered at D:\ComplexAnalysis\rocqwash\engine\orchestrator\demo\spool-spec-negvec\wrapper-demo-spec-negvec.dwf.ts (the bridge face is HOST-LAUNCHED ONLY: launching it is the host's act; nothing was self-launched)
- packet: D:\ComplexAnalysis\rocqwash\engine\orchestrator\demo\spool-spec-negvec\packets\0-demo-spec-negvec-seat.packet.json seat=demo-spec-negvec-seat ask_sha256=38442aae2b15

## 4. Fix-until-green loop

- green=True rounds=1 cap=3
- target 0.gate.atom-reference-check (compile=False): green=True rounds_run=1 wall_suspect=False
- escalation valve fired: False
- spiral flags: none
- wall family: none

## 5. Typed receipts

- demo-spec-negvec-seat.json: seat=demo-spec-negvec-seat state=PASS family=seat sha256=418df9a039f9

## 6. Branch table

- no branch row fired on the card symptoms (mechanical equality match; RT-01..RT-08 scanned)
- artifact gate map: compile faces (.v heavy build)->RT-02; CI symptom faces->RT-01; receipt/delivery acceptance->RT-05; register/prose faces->RT-07; machine-arithmetic transcription->RT-08

## 7. PRM close and seeded negatives

- prm_close status: adjudicated
- pack_md5=1f687c8dbdc0bf8b62ff578458b9d948 route=None ledger_id=PRM-planner-demo-spec-negvec-0-9bb54ba5 verdict=pending
- seeded-negative point: armed-off (no dispatcher negatives supplied; lane sides never self-cast negatives)
- promotion: none (trigger requires loop green + adjudicator acceptance + gap-born plan)

## 8. Evidence and not covered

- RED OR-C7-RECEIPT-SHAPE field=spool.zcode-bridge-context.json :: receipt packet key set is ['seats', 'shared', 'spool_dir', 'wave_id', 'wave_version']; the strict contract is ['seat', 'state', 'evidence']
- not covered: seat execution waits on the spawn driver face (engine/carriers/zcode_bridge.py); this receipt proves the driver-side loop and PRM legs only
