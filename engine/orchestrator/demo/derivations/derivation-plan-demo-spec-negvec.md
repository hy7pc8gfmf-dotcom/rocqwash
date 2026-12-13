# derivation-plan-demo-spec-negvec -- planner criteria volume

- face: planner.py v1.0.0 (decision tier T2)
- plan: `D:\ComplexAnalysis\rocqwash\engine\orchestrator\demo\plans\demo-spec-negvec.plan.json`
- coverage rule: planner-coverage/1 (mechanical; documented in the planner module docstring)
- class: covered

## Criteria rows (decision.json criteria_lines, verbatim ids and rules)

| id | rule | verdict |
|----|------|---------|
| ADJ-C01 | coverage: the lookup surface must cover the active request classes; T1 closed at 14 routing scenarios + 24 action names,... | held |
| ADJ-C02 | determinism: the plan shape must be schema-checkable and every step citable to an atom (zero-skip law) | held |
| ADJ-C03 | error economics: blast radius of a wrong plan vs delay cost of GAP refusal must be bounded | held |
| ADJ-C04 | growth: the tier must let the index grow; sedimentation is the growth loop the architecture requires | held |
| ADJ-C05 | economy: planner cost vs manual plan casting cost; trigger frequency bounded | held |
| ADJ-C10 | zeroth step is FOUR gates in fixed order (skills, cards, docs, constraints) ending in the typed declaration template | held |
| ADJ-C11 | skills loading is three-stage: Skill tool first, skills_get MCP face fallback, both failed = loud registration never sil... | held |
| ADJ-C12 | PRM judgment sits at CLOSE (seat level P1 via receipt_adjudicator five-point chain; wave level P2 at runner stage 6); bi... | held |
| ADJ-C13 | constraint atoms grouped by artifact-type families A/B/C per FAMILY_RULES; the labels carry no on-disk canonical; a stan... | held |
| ADJ-C14 | candidate cards capped at 8 as a HARD ceiling; a cap request above 8 is a usage fault, never a silent clamp | held |
| ADJ-C15 | typed declaration gate rejects a missing or fabricated first-reply declaration (skillsLoaded / cardsRead / standards) me... | held |
| ADJ-C16 | result_schema_ref is shape-checked only and carried into ask slots; mechanical result-schema checking is NOT implemented... | held |
| ADJ-C17 | a model-session driver is the THIRD carrier form: admitted by dropping one file plus the registry binding, zero runner c... | held |
| ADJ-C18 | settlement currency is the spool packet {seat, state, evidence}; state in PASS|FAIL|SKIPPED-honest; an unreachable or re... | held |
| ADJ-C19 | seat settlement is content-hash replay; journal rows are append-only five-key records; resume equals replay; the last ro... | held |
| ADJ-C20 | injection is paths-not-contents: the slot map carries paths and ids only; round counters are volatile and never baked in... | held |
| ADJ-C21 | the issued ask bytes are pinned (ask_sha256) BEFORE hooks run; ask_transform appends only, so the issued ask stays a pre... | held |
| ADJ-C22 | every PRM/MCP face call lands one nine-field five-class feedback row; the sink slot runs even when empty; zero calls = z... | held |
| ADJ-C23 | registration state today: before_intake=task_intake.py, receipt_adjudicator=prm_close.py, after_route/ask_transform/feed... | held |
| ADJ-C30 | loop green = the whole mapped gate-set proven on the SAME board-consistent state; compile artifacts use the four-evidenc... | held |
| ADJ-C31 | round cap = 3 on the same target; the cap feeds the escalation valve, not blind retries (regression experience value, fl... | held |
| ADJ-C32 | escalation valve = 2 consecutive failures on the same target -> escalate to the dispatcher with the three elements; the ... | held |
| ADJ-C33 | spiral signal = the same error message appears >= 2 rounds; killing different errors one by one is new information = hea... | held |
| ADJ-C34 | branch routing follows the round3 routing atoms, one hop to the canonical, never solo-domain adjudication | held |
| ADJ-C35 | seeded negatives: dispatcher-sealed >= 3 fake-green rows mixed into the round-4 pilot judge leg; lane packages carry no ... | held |
| ADJ-C37 | every conclusion carries path:line or the exact command and output; not-run is recorded as not-run; gaps are named hones... | held |

## Matched atoms (mechanical coverage report)

| id | origin | score | symptom hits | keyword hits |
|----|--------|-------|--------------|--------------|
| x3-r05 | index | 3 | 修复稿要不要重跑机械电池 | - |

## Per-phase atom citations (gate 2 read-out)

- phase `route-and-execute`: x3-r05

## Self-validation gates

- gate 1 (rwf_spec validate, subprocess python -I): rc=0; argv=`C:\Program Files\Python313\python.exe -I D:\ComplexAnalysis\rocqwash\engine\rwf_spec.py validate D:\ComplexAnalysis\rocqwash\engine\orchestrator\demo\plans\demo-spec-negvec.plan.json`
- gate 2 (atom-reference checker, this face): see the citation read-out above

## Task card identity

- task_id: demo-spec-negvec
- goal: 给 engine/rwf_spec.py 增补一个 spec 负形自检向量
- card symptoms: 修复稿要不要重跑机械电池
