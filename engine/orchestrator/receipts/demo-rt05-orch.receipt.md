# orchestrated run receipt -- demo-rt05-orch

VERDICT=GREEN

## 1. Intake

- block: task-intake-zeroth-step/1 status=GREEN ledger_row_id=demo-rt05-orch (disposition skipped-settled)
- index_ref: {'path': 'D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/index.json', 'schema_verbatim': 'cw.techdoc-vault-index/2.1', 'built_at_verbatim': '2026-12-12 16:46:40', 'records_loaded': 272, 'records_declared': 272}

## 2. Plan and validation

- plan: orchestrator/demo/plans\demo-rt05-orch.plan.json (sha256 6d939491509a0d95d8c27be890d26d7dac6b0cfdd2e464cc307d28e605a26c88)
- class: covered
- gate 1 (rwf_spec validate, subprocess python -I): rc=0
- gate 2 (atom-reference checker): green; cites {"route-and-execute": ["RT-05"]}
- matched atoms: RT-05

## 3. Seat packets

- spawn driver engine/carriers/zcode_bridge.py: deployed
- spawn: wrapper rendered at orchestrator/demo/spool\wrapper-demo-rt05-orch.dwf.ts (the bridge face is HOST-LAUNCHED ONLY: launching it is the host's act; nothing was self-launched)
- packet: orchestrator/demo/spool\packets\0-demo-rt05-orch-seat.packet.json seat=demo-rt05-orch-seat ask_sha256=b4b02a507419

## 4. Fix-until-green loop

- green=True rounds=1 cap=3
- target 0.gate.atom-reference-check (compile=False): green=True rounds_run=1 wall_suspect=False
- escalation valve fired: False
- spiral flags: none
- wall family: none

## 5. Typed receipts

- no receipt packet landed in the spool top level (no driver deployed and no gate site dropped one); nothing was fabricated

## 6. Branch table

- RT-05 (prm 判级怎么打, 回执怎么组包): PRM five-point chain pack->judge->release->score->ledger runs in full; INSUFFICIENT never fabricates a MATCH; a fabricated wound_closed=true is refused [routing.jsonl:5]
- artifact gate map: compile faces (.v heavy build)->RT-02; CI symptom faces->RT-01; receipt/delivery acceptance->RT-05; register/prose faces->RT-07; machine-arithmetic transcription->RT-08

## 7. PRM close and seeded negatives

- prm_close status: skipped-honest
- reason: no receipts declared in context; nothing was adjudicated and nothing was fabricated
- seeded-negative point: armed-off (no dispatcher negatives supplied; lane sides never self-cast negatives)
- promotion: none (trigger requires loop green + adjudicator acceptance + gap-born plan)

## 8. Evidence and not covered

- RED OR-C7-RECEIPT-SHAPE field=spool.zcode-bridge-context.json :: receipt packet key set is ['seats', 'shared', 'spool_dir', 'wave_id', 'wave_version']; the strict contract is ['seat', 'state', 'evidence']
- not covered: seat execution waits on the spawn driver face (engine/carriers/zcode_bridge.py); this receipt proves the driver-side loop and PRM legs only
