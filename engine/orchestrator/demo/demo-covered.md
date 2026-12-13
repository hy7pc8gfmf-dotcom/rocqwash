# demo-covered — COVERED 卡过编排核心（现场演示席回执）

- 席: 演示执行席（live demonstration seat）
- 判定日: 2026-12-12
- 驱动方式: 编排核心函数面 `rwf_orchestrator.run()`（ask 点名 CLI/functions 面；未重实现任何引擎逻辑；驱动壳 `demo/_drive_orchestrator.py` 仅转参调用＋打印 summary）
- 任务卡: `demo/card-spec-negvec.json` — `{task_id: "demo-spec-negvec", goal: "给 engine/rwf_spec.py 增补一个 spec 负形自检向量", symptoms: ["修复稿要不要重跑机械电池"], artifact_types: ["A"]}`
- 引擎回执（八节全量）: `demo/receipts/demo-spec-negvec.receipt.md`（VERDICT=GREEN）
- 写域声明: 本回执及全部演示产物落 `engine/orchestrator/demo/`；唯一的域外写＝任务本体授权的机械编辑 `engine/rwf_spec.py`（计划点名工件；bak 先行）。

## 〇 第零步申报（四门）

- skillsLoaded: `cw-heavy-piece-joint`（v1.0·Skill 工具装载成功）＋ `cw-ci-sop`（v2.17 现行面·Skill 工具装载成功）
- cardsRead: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（点名卡·全文 57 行已读）
- standards: 判据表先铸（decision.json criteria_lines）→ 逐项评估 → 结论自然读出；引擎代码纪律（纯 stdlib·bak 先行·fail-loud·ASCII 件名·selftest rc0）；报告标准（每结论附 path:line 或命令＋输出；未实跑记未运行）

## 一 生成的计划（逐字·`demo/plans/demo-spec-negvec.plan.json`·sha256 ee62afcdc10bf1b01316c7853b75a1ad40dcc2a1b2ed687d64b2b3d6d3a555c7）

```json
{
 "wave": {
  "id": "demo-spec-negvec",
  "version": "1.0.0",
  "budget": 60,
  "carrier": "dry_run"
 },
 "shared": null,
 "phases": [
  {
   "name": "route-and-execute",
   "join": "seq",
   "seats": [
    {
     "name": "demo-spec-negvec-seat",
     "ask_template": "Orchestrated seat for plan demo-spec-negvec (planner-coverage/1). Class provenance: x3-r05. Write the typed receipt {\"seat\", \"state\", \"evidence\"} as one JSON packet into the spool top level {{spool.path}}; states PASS|FAIL|SKIPPED-honest; never fabricate a receipt.",
     "result_schema_ref": "typed-receipt/1"
    }
   ],
   "gates": [
    {
     "name": "atom-reference-check",
     "cmd": [
      "C:\\Program Files\\Python313\\python.exe",
      "-I",
      "D:\\ComplexAnalysis\\rocqwash\\engine\\orchestrator\\planner.py",
      "check-atoms",
      "--plan",
      "D:\\ComplexAnalysis\\rocqwash\\engine\\orchestrator\\demo\\plans\\demo-spec-negvec.plan.json",
      "--gaps",
      "D:\\ComplexAnalysis\\rocqwash\\engine\\orchestrator\\demo\\gaps-demo.jsonl",
      "--sediment",
      "D:\\ComplexAnalysis\\rocqwash\\engine\\orchestrator\\demo\\sediment-demo.jsonl"
     ],
     "expect_rc": 0,
     "capture_stderr": true
    }
   ]
  }
 ],
 "plugins": {
  "before_intake": [],
  "after_route": [],
  "ask_transform": [],
  "receipt_adjudicator": [],
  "feedback_sink": []
 },
 "prm": {
  "enabled": true,
  "rubric_ver": "R-PRM-1.3",
  "domain": "planner-demo-spec-negvec"
 },
 "holes": []
}
```

计划出处: planner.issue_plan（planner.py:792-848）→ 覆盖判 x3-r05 命中 → build_plan（planner.py:440-510）→ write_plan → gate 1（rwf_spec validate 子进程·正典 argv 形 ADJ-X1，planner.py:679-691）→ gate 2（check-atoms，planner.py:694-709）→ 派生卷 `demo/derivations/derivation-plan-demo-spec-negvec.md`。

## 二 逐步执行证据（命令＋输出）

**步 0·基线自检（编辑前·四件面）**
```
命令: python -I rwf_spec.py selftest            → SELFTEST 14/14 vectors pass; RC_SPEC=0
命令: python -I rwf_run.py selftest             → SELFTEST 12/12 vectors pass; RC_RUN=0
命令: python -I orchestrator/planner.py selftest → planner selftest: PASS; RC_PLANNER=0
命令: python -I orchestrator/rwf_orchestrator.py selftest → rwf_orchestrator selftest: PASS; RC_ORCH=0
```

**步 1·铸卡＋机械预验（planner 自身 lookup/match 函数·非人工判）**
```
命令: python -I -c "... planner.lookup_surface(); planner.match_atoms(card, atoms) ..."
输出: lookup surface atoms: 14
      --- covered demo-spec-negvec covered= True
      match: {"id": "x3-r05", "origin": "index", "score": 3,
              "symptom_hits": ["修复稿要不要重跑机械电池"], "keyword_hits": []}
```
覆盖判据（planner.py:48-55 docstring·:394-422 match_atoms）: 一症状精确命中＝score 3 ≥ 3 → COVERED。

**步 2·首程 intake 拒卡（fail-loud 实录·引擎牙口实证）**
```
命令: python -I _drive_orchestrator.py card-spec-negvec.json spool-spec-negvec   （初版卡 artifact_types: [".py"]）
输出: task_intake.IntakeUsageError: task_card.artifact_types must be a non-empty list
      drawn from ('A', 'B', 'C'), got ['.py']   →  RunFault OR-F-INTAKE-USAGE, rc=1
```
契约锚: task_intake.py:567-573（artifact_types ∈ FAMILY_LETTERS）＋:172-177（A＝code faces .v/.Lean/.py）。正卡 `artifact_types: ["A"]` 后重发。

**步 3·驱动第一程（intake→plan→validate→packets→spawn→loop→prm→receipt）**
```
命令: python -I _drive_orchestrator.py card-spec-negvec.json spool-spec-negvec
输出（summary 节选）: exit_code=0 · plan_status="covered" · verdict="GREEN" · loop_green=true
      loop_rounds=1 · prm_status="skipped-honest" · promotion=null · driver_present=true
      spawn: wrapper_written=true, launched_by="host-only (engine cannot self-launch)"
      red_lines: ["RED OR-C7-RECEIPT-SHAPE field=spool.zcode-bridge-context.json :: ..."]
      receipt_records: []
```
loop 闸实跑输出（`spool-spec-negvec/gates/0.gate.atom-reference-check.out.txt`）:
```
{"cites": {"route-and-execute": ["x3-r05"]}}
GREEN planner check-atoms
```

**步 4·席执行（计划的席＝本席）**

读封包: `spool-spec-negvec/asks/0-demo-spec-negvec-seat.md`（ask 逐字见引擎回执§3 所引 ask_template 渲染形）＋ `packets/0-demo-spec-negvec-seat.packet.json`（恰 16 键·zeroth_step_block 携四门块·ledger_row_id=demo-spec-negvec·receipt_expectation={keys [seat,state,evidence], states [PASS,FAIL,SKIPPED-honest]}）。

机械任务执行（bak 先行 → 增补负形向量 → 全电池重跑）:
```
命令: cp rwf_spec.py rwf_spec.py.bak-pre-negvec-20261212
输出: d8e9f37aa42609420e5210f0c24e448f *rwf_spec.py        （md5 双证同字节）
      d8e9f37aa42609420e5210f0c24e448f *rwf_spec.py.bak-pre-negvec-20261212

编辑: engine/rwf_spec.py 增补 _spec_red_vector_malformed()（:745-768）＋接线 run_selftest（:855）。
      负形断言: 畸形 spec 字节（b"{not valid json"）→ validate_file 返回 rc=RC_RED 且
      RED PH-C7-JSONPARSE field=<root>，且 journal 零行（红在 journal 腿之前返回，
      rwf_spec.py:574-578 路径实读）。

命令: python -I rwf_spec.py selftest
输出: PASS v15 malformed spec bytes reject as a red, journal untouched
      (want rc1 with PH-C7-JSONPARSE field=<root>, no journal row)
      SELFTEST 15/15 vectors pass ; RC_SPEC_AFTER=0   （全电池重跑·非单向量）

回归: python -I rwf_run.py selftest → 12/12 rc0 ; planner selftest → PASS ;
      rwf_orchestrator selftest → PASS   （引擎编辑零回归）
```

typed receipt 落盘（spool 顶层·恰三键）:
```
文件: spool-spec-negvec/demo-spec-negvec-seat.json
内容: {"seat": "demo-spec-negvec-seat", "state": "PASS", "evidence": "python -I rwf_spec.py
      selftest -> SELFTEST 15/15 vectors pass rc=0 ... v15 added at rwf_spec.py:745-768,
      wired at rwf_spec.py:855; baseline 14/14 rc0; backup ...bak-pre-negvec-20261212
      (md5 d8e9f37aa42609420e5210f0c24e448f)"}
```

**步 5·驱动第二程（journal 重放＋回执摄入）**
```
命令: python -I _drive_orchestrator.py card-spec-negvec.json spool-spec-negvec
输出（summary 节选）: exit_code=0 · verdict="GREEN" · prm_status="adjudicated"
      receipt_records: [{seat: demo-spec-negvec-seat, state: PASS, family: seat,
                         sha256: 418df9a039f91605086b844898b4be3c01025292931d76d182a948a26cb3f253}]
      spawn: wrapper_preexisting=true, wrapper_written=false（桥面幂等）
```
journal 重放证据（`demo/demo-spec-negvec.orchestrator.jsonl`·九行全量在盘）:
- 0.intake/0.plan/0.validate/0.packet/0.spawn/0.gate 六步同 sha → skipped-settled（零重复行·resume=replay）
- prm.close 两行追加: `prm#skipped-honest`（第一程）→ `prm#adjudicated`（第二程·末行＝现结算）
- 第二程引擎回执§1: `disposition skipped-settled`；§5: 我的 seat 回执收录；§7: `prm_close status: adjudicated · pack_md5=1f687c8dbdc0bf8b62ff578458b9d948 · route=None · ledger_id=PRM-planner-demo-spec-negvec-0-9bb54ba5 · verdict=pending`

## 三 判据线点火表（decision.json criteria_lines 逐行对照）

| 判据 | 点火情况 | 证据锚 |
|------|---------|--------|
| ADJ-C01（覆盖） | **点火**·covered 侧: 14 原子查表 x3-r05 症状精确命中 score 3 | 步 1 预验输出；demo/derivations/derivation-plan-demo-spec-negvec.md matched-atoms 表 |
| ADJ-C02（确定性/schema 可机检） | **点火**·计划形过 gate 1（rwf_spec validate rc=0·严格六顶键＋R1-R6） | 引擎回执§2 `gate 1 rc=0`；反馈行 argv 实录 |
| ADJ-C05（经济/零 LLM 装配） | **点火**·计划由 (card,index,ledger) 确定性函数铸出·同输入字节同计划 | planner.py:792-848；planner selftest t06 determinism PASS |
| ADJ-C16（result_schema_ref 仅形检） | **点火**·`typed-receipt/1` 随槽下传（packet 键 15），机械结果 schema 校验未实现（GAP-SPAWN-R2 如实） | packet keys 实读；decision.json spawn_contract.result_schema_ref |
| ADJ-C17（第三 carrier 形/零 runner 改动） | **点火**·zcode_bridge.py 已部署→wrapper 渲染 host-launch-only·零自启 | spawn summary `launched_by: host-only`；rwf_orchestrator.py:1109-1161 |
| ADJ-C18（结算货币=typed receipt） | **点火**·席结算＝{seat,state,evidence} 恰三键包·state=PASS·证据带命令＋输出 | 步 4 receipt 文件＋步 5 receipt_records 摄入 |
| ADJ-C19（journal 五键追加/重放/末行现结算） | **点火**·六步 skipped-settled 零重行；prm.close 双行追加·末行 adjudicated | 步 5 journal 九行实录 |
| ADJ-C20（paths-not-contents） | **点火**·封包携 ask PATH＋sha256（ask_sha256=38442aae2b15…）非字节 | packet keys＋引擎回执§3 |
| ADJ-C22（每次 face 调用一行九字段反馈） | **点火**·6 行落 `demo/demo-spec-negvec.feedback.jsonl`（L0-mechanical×4＋prm_pack＋prm_ledger·kind 全 worked） | 反馈文件逐行在盘 |
| ADJ-C23（现役注册态/feedback_sink 空→驱动内建 sink） | **点火**·registry 五槽（before_intake=task_intake·receipt_adjudicator=prm_close·余空）·驱动 FeedbackSink 即诚实内建 sink | rwf_orchestrator.py:331-348 docstring；plugins/registry.json |
| ADJ-C30（环绿=同轮同盘面全闸集） | **点火**·round 1 单轮全闸绿（compile=False→RC 证）·零跨轮拼绿 | 引擎回执§4 `green=True rounds=1 cap=3` |
| ADJ-C31/C32（轮帽 3/升级阀） | **未触发（如实）**·一次即绿·valve_fired=False·零螺旋旗 | 引擎回执§4 |
| ADJ-C12（PRM 判定在收口；无包窗口如实） | **点火**·第一程无回执→skipped-honest（禁 MATCH）；第二程 pack→ledger 走齐·无 judge hook→route=None→ledger verdict=pending（admission 未虚铸） | 引擎回执§7 两程对照 |
| T2 沉淀触发（decision sedimentation.trigger） | **未触发（机械正确）**·covered 类自拥原子→promotion=None（planner.promote 拒非 gap 计划） | summary promotion=null；planner.py:855-866 |
| ADJ-C37（报告标准） | **点火**·本回执每结论附命令＋输出或 path:line；未跑项记未跑 | 本卷 |

## 四 诚实边界（未跑/实测异常/开放债）

1. **引擎实录红一行**: `RED OR-C7-RECEIPT-SHAPE field=spool.zcode-bridge-context.json`——spawn 面写的桥上下文文件（键 seats/shared/spool_dir/wave_id/wave_version）被回执摄入扫如实记形红。这是引擎行为实录（ingest 扫顶层 *.json，rwf_orchestrator.py:490-536）；verdict 判定式（:1255-1257）只看 loop green＋negative hard reds＋prm status，故不翻绿——如实记录，不改引擎，不动闸（禁忌 12 同律）。
2. **judge 腿未跑**: 无 --judge-hook（演示单未供盲评钩）→ PRM 链 pack/prm_ledger 两点实跑，route=None，ledger verdict=pending——admission 未虚铸（G1 同律）。五点链全通需 judge hook＋封存负例（本波未供）。
3. **席工件的机器验证面**: v15 的验证＝`python -I rwf_spec.py selftest` 15/15 rc0（本席实跑）；无 coqc/PA/MAGIC/MTIME 证（本工件是纯 Python 面·非 .v·evidence-four 的 compile 分类不适用·loop classify_target 判 compile=False 只取 RC 证·rwf_orchestrator.py:661-680）。
4. **未跑**: --negatives 负例电池（派发方未供封存负例·armed-off 如实）；CLI `run` 子命令面（函数面驱动；CLI selftest 子命令已跑 rc0）。
5. **域外写全录**: 仅 `engine/rwf_spec.py`（任务本体授权·bak 在盘 md5 d8e9f37a…）——其余一切写均落 `engine/orchestrator/demo/`。

——判毕 2026-12-12·COVERED 期望兑现（index-covered lookup plan→席机械执行→typed receipt→摄入→adjudicated 收口）·verdict GREEN
