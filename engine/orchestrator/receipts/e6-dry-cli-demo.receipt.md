# orchestrated run receipt -- e6-dry-cli-demo

VERDICT=PLAN

## 1. Intake

- block: task-intake-zeroth-step/1 status=GREEN ledger_row_id=e6-dry-cli-demo (disposition fresh)
- index_ref: {'path': 'C:/Users/Live/AppData/Local/Temp/e6_cli_battery/index.json', 'schema_verbatim': 'corpus-index/1', 'built_at_verbatim': 'f', 'records_loaded': 1, 'records_declared': 1}

## 2. Plan and validation

- plan: C:/Users/Live/AppData/Local/Temp/e6_cli_battery/plans\e6-dry-cli-demo.plan.json (sha256 5230643fbe37fb710f35c818bc6f91a7bcc3fc81b85ed3377a4482145ef0f2bf)
- class: covered
- gate 1 (rwf_spec validate, subprocess python -I): rc=0
- gate 2 (atom-reference checker): green; cites {"route-and-execute": ["RT-05"]}
- matched atoms: RT-05

## 3. Seat packets

- spawn driver engine/carriers/zcode_bridge.py: deployed
- spawn: dry-run: the driver face is not consulted (planning only)
- packet: C:/Users/Live/AppData/Local/Temp/e6_cli_battery/spool\packets\0-e6-dry-cli-demo-seat.packet.json seat=e6-dry-cli-demo-seat ask_sha256=9be6234dab0b

## 4. Fix-until-green loop

- dry-run: no gate executed; no carrier or PRM face consulted (verdict PLAN, single-sourced with the receipt first line and the exit code)

## 5. Typed receipts

- no receipt packet landed in the spool top level (no driver deployed and no gate site dropped one); nothing was fabricated

## 6. Branch table

- RT-05 (回执怎么组包): PRM five-point chain pack->judge->release->score->ledger runs in full; INSUFFICIENT never fabricates a MATCH; a fabricated wound_closed=true is refused [routing.jsonl:5]
- artifact gate map (receipt display surface; loop dynamics consume only the RT-02 compile row via gate_map_row): compile faces (.v heavy build)->RT-02; CI symptom faces->RT-01; receipt/delivery acceptance->RT-05; register/prose faces->RT-07; machine-arithmetic transcription->RT-08

## 7. PRM close and seeded negatives

- prm_close status: skipped-honest
- reason: dry-run: no gate, carrier, or PRM face is invoked and nothing is adjudicated
- seeded-negative point: armed-off (no dispatcher negatives supplied; lane sides never self-cast negatives)
- promotion: none (trigger requires loop green + adjudicator acceptance + gap-born plan)

## 8. Evidence and not covered

- no RED line was produced by this run
- not covered: seat execution waits on the spawn driver face (engine/carriers/zcode_bridge.py); this receipt proves the driver-side loop and PRM legs only
