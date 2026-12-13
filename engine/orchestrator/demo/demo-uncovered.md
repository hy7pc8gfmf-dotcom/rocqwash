# demo-uncovered — UNCOVERED 卡过编排核心（tier 路由 gap 路径·现场演示席回执）

- 席: 演示执行席（live demonstration seat）
- 判定日: 2026-12-12
- 驱动方式: 编排核心函数面 `rwf_orchestrator.run()`（驱动壳 `demo/_drive_orchestrator.py` 仅转参调用＋打印 summary·零重实现）
- 任务卡: `demo/card-wave-vis.json` — `{task_id: "demo-wave-vis", goal: "给 rwf 引擎补一个 wave 可视化面（波图渲染）", symptoms: ["波图渲染怎么挂进引擎面"], artifact_types: ["A"]}`
- 引擎回执（八节全量）: `demo/receipts/demo-wave-vis.receipt.md`（VERDICT=GREEN）
- ask 三段期望逐一兑现: planner draft（gap-born schema 束缚稿）→ schema validation（gate 1 rc=0）→ GAP-[PLAN] 沉淀登记（GAP-PLAN-1 行·HP1·沉淀契约在行）

## 〇 第零步申报（四门）

- skillsLoaded: `cw-heavy-piece-joint`（v1.0）＋ `cw-ci-sop`（v2.17）——Skill 工具装载成功
- cardsRead: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（全文 57 行）
- standards: 同 covered 卷（判据先铸·机械合并·fail-loud·报告标准 path:line/命令＋输出）

## 一 生成的计划（逐字·`demo/plans/demo-wave-vis.plan.json`·sha256 0693ddf43714fb509a8ef7e67fb6187692f061b0255da6df276d9912d9e031f3）

```json
{
 "wave": {
  "id": "demo-wave-vis",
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
     "name": "demo-wave-vis-seat",
     "ask_template": "Orchestrated seat for plan demo-wave-vis (planner-coverage/1). Class provenance: GAP-PLAN-1. Write the typed receipt {\"seat\", \"state\", \"evidence\"} as one JSON packet into the spool top level {{spool.path}}; states PASS|FAIL|SKIPPED-honest; never fabricate a receipt.",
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
      "D:\\ComplexAnalysis\\rocqwash\\engine\\orchestrator\\demo\\plans\\demo-wave-vis.plan.json",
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
  "domain": "planner-demo-wave-vis"
 },
 "holes": [
  {
   "name": "gap-gap-plan-1",
   "type": "gap-registration"
  }
 ]
}
```

gap-born 稿三标记: ①ask_template 溯源＝`GAP-PLAN-1`（非原子 id）②holes 携 `{name: gap-gap-plan-1, type: gap-registration}` ③phases 零原子引用——由在册 GAP 行号豁免（planner.py:525-556 check_atom_refs 的 gap_ids 容忍道），非红。

## 二 逐步执行证据（命令＋输出）

**步 1·机械预验（覆盖判＝planner 自身函数·非人工判）**
```
命令: python -I -c "... planner.lookup_surface(); planner.match_atoms(card, atoms) ..."
输出: --- uncovered demo-wave-vis covered= False     （零匹配·零症状命中·零双关键词命中）
```

**步 2·驱动（单程全管线）**
```
命令: python -I _drive_orchestrator.py card-wave-vis.json spool-wave-vis
输出（summary 节选）: exit_code=0 · plan_status="gap" · verdict="GREEN" · loop_green=true
      loop_rounds=1 · prm_status="skipped-honest" · promotion=null · driver_present=true
      spawn: wrapper_written=true · launched_by="host-only (engine cannot self-launch)"
      receipt_records: []
```

**步 3·GAP-[PLAN] 沉淀登记（HP1 行·逐字·`demo/gaps-demo.jsonl` 唯一行）**
```json
{"contract": "a green close of the gap-born draft promotes exactly one routing atom into the sediment stream (routing-sediment.jsonl); the canonical rebuild (HP2) audits promotions", "gap_id": "GAP-PLAN-1", "goal": "给 rwf 引擎补一个 wave 可视化面（波图渲染）", "human_review_point": "HP1", "match_report": [], "reason": "task class not covered by the lookup surface (coverage rule planner-coverage/1: zero exact symptom hits, fewer than two exact keyword hits on every atom)", "status": "open", "task_id": "demo-wave-vis"}
```
登记机制: register_gap（planner.py:625-650）——编号纯由 registry 字节推导（_next_gap_number·无钟无计数器态）；追加-only；reason 载覆盖规则版本；contract 载沉淀契约。

**步 4·双自验证闸**
```
gate 1（schema validation）: 引擎回执§2 `gate 1 (rwf_spec validate, subprocess python -I): rc=0`
gate 2（atom-reference check）: loop 闸实跑输出 spool-wave-vis/gates/0.gate.atom-reference-check.out.txt:
    {"cites": {"route-and-execute": []}}
    GREEN planner check-atoms
    （零原子引用由在册 GAP-PLAN-1 行豁免＝诚实 gap-born 稿道·非红）
```

**步 5·journal（`demo/demo-wave-vis.orchestrator.jsonl` 七行）**
0.intake(fresh)→0.plan(gap)→0.validate(RC=0)→0.packet.EMITTED→0.spawn.RENDERED→0.gate.GREEN→prm.close(skipped-honest)→receipt(GREEN)。零虚行。

## 三 判据线点火表

| 判据 | 点火情况 | 证据锚 |
|------|---------|--------|
| ADJ-C01（覆盖·miss 侧） | **点火**·T1 查表面 14 原子零命中→类不覆盖→不拒收而入 T2 生长道（查表∪规划通道） | 步 1 预验输出；decision.json plan_tier=T2 |
| ADJ-C02（确定性/schema 可机检） | **点火**·gap 稿同为 rwf-wave/1 严格形·gate 1 rc=0·零跳步（逐步可引原子/GAP 行） | 引擎回执§2；步 4 |
| ADJ-C04（生长/沉淀＝架构必需环） | **点火**·GAP-PLAN-1 行携沉淀契约；触发器（loop green＋adjudicator 接受＋gap-born）如实未满→promotion=None | 步 3 行文；summary promotion=null |
| decision sedimentation.fallback | **未触发（如实）**·planner 无红（schema 绿＋atom 引用合法豁免）→不落 T1 拒收道；T2 失败分支不弱于 T1 的红线本波未演练 | summary red_lines 仅 bridge-context 形红一行 |
| decision sedimentation.human_review_points HP1 | **点火**·miss 类首现行＝GAP-PLAN-1（status open·候人审·人可供给现成原子拉回查表面） | 步 3 行 `human_review_point: HP1` |
| HP2 | **未触发（如实）**·canonical 重建仪式未跑（无晋升物可审） | sediment-demo.jsonl 空 |
| ADJ-C13（A/B/C 约束族随块下发＋常设 GAP 行） | **点火**·packet zeroth_step_block.gate_4_constraints.families.A（label "code faces (.v/.Lean/.py)"·原子带 abs_path/md5）＋GAP-[ROUND3]-INTAKE-ABC-FAMILY 常设行随块 | spool-wave-vis/packets/0-demo-wave-vis-seat.packet.json 实读 |
| ADJ-C17/C18（carrier/receipt 契约） | **点火**·wrapper 渲染 host-only；席位未执行→零 typed receipt·§5 如实「nothing was fabricated」 | 引擎回执§3/§5 |
| ADJ-C19（journal 追加/重放） | **点火**·七行五键追加-only；ts_kind 恒量零钟 | 步 5 |
| ADJ-C22（反馈行） | **点火**·2 行 L0-mechanical（gate1 worked＋spawn worked）落 `demo/demo-wave-vis.feedback.jsonl` | 反馈文件在盘 |
| ADJ-C30/C31/C32 | **点火/未触发**·round 1 全闸绿（cap 3·valve 未燃·零螺旋） | 引擎回执§4 |
| ADJ-C12（PRM 在收口·无包窗口如实） | **点火**·零回执→prm_close skipped-honest「nothing was adjudicated and nothing was fabricated」 | 引擎回执§7 |
| ADJ-C37（报告标准） | **点火**·本卷每结论带命令＋输出或 path:line | 本卷 |

## 四 诚实边界

1. **席未执行**: 本票只演示 tier 路由（draft→validation→GAP 登记）——波图渲染工件未铸、未验证；引擎回执§8 如实「seat execution waits on the spawn driver face…this receipt proves the driver-side loop and PRM legs only」。typed receipt 零落＝零伪造（若席执行且绿且 adjudicator 接受，则恰晋升一个 sediment 原子——本波未至）。
2. **GAP 行仍 open**: GAP-PLAN-1 无 close 行（closed-red 道未走——planner 零红）；HP1 人审点悬置如实。
3. **同款实录红一行**: `RED OR-C7-RECEIPT-SHAPE field=spool.zcode-bridge-context.json`（桥上下文非回执包·摄入扫如实记形·见 covered 卷§四.1）。
4. **未跑**: 负例电池（armed-off）；judge hook 面；sediment 原子晋升（触发器三条件未齐）。
5. **写域**: 本票一切写均落 `engine/orchestrator/demo/`（plans/spool-wave-vis/journal/receipts/gaps-demo.jsonl/feedback/derivations/本回执）——零域外写。

——判毕 2026-12-12·UNCOVERED 期望兑现（tier-routed path: planner draft → schema validation → GAP-[PLAN]-1 沉淀登记）·verdict GREEN·零伪造
