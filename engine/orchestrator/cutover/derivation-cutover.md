# derivation-cutover —— 日常任务切 rwf 切换仪式规格（cutover ceremony spec）

- 卷面: `engine/orchestrator/cutover/derivation-cutover.md`（本席唯一写件·写域仅 `D:/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/`）
- 席位: 切换仪式规格席（cutover ceremony spec seat·max 5 rounds）
- 判定日: 2026-12-12
- 命题: **什么才能证明「日常任务切 rwf」**——判据先铸、逐项评估、结论自然读出（禁主观跳步）
- 本卷性质: 规格卷（spec）——铸判据与验收判读，不执行切换本身；切换执行＝后续仪式席按本卷 §3/§4 逐腿跑
- 权威链: 构造性宪法 > 引擎代码面（code authoritative）> 裁决和解卷（ADJUDICATION-orchestration.md）> 语料原子（WFM 行·md5 钉）> 本席实跑输出

---

## §0 第零步申报（已载技能＋已读卡）

- skillsLoaded: `cw-heavy-piece-joint`（v1.0 全文·Skill 工具装载成功）＋ `cw-ci-sop`（v2.17 现行面·Skill 工具装载成功）
- cardsRead: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（点名卡·全文 58 行已读·含 :52 rwf v0.1 复刻 / :54 v0.2 触发层 / :22 PRM 首嵌 / :44 zb22 wound_closed 虚报拒收 / :46 五点链 lane 侧闭环判例）
- ask 点名路径已读: `engine/templates/wrapper-template.dwf.ts`（全文 214 行·首命令 `ls + grep -c "@@"` = 文件在·4 行含 @@＝四占位符各一行·与 v12 自检契约咬合）
- 治理/注册/推岸/重基面律: 本席零合并、零新开 PR、零引擎代码改动、零宿主设置改动（无 bak 义务触发）、凭据零接触、钩子零网络（本席未注册任何钩子）

---

## §1 判据表先铸（六判据·每判据带依据锚）

| id | 判据（一行） | 依据锚 | 锚类 |
|----|--------------|--------|------|
| CUT-C1 | 演示任务卡必须小、真、机械、**index-covered**——covered 由 planner-coverage/1 机械规则在真查表面（14 原子）上判出，非口宣 | `planner.py:46-55`（覆盖规则）＋`planner.py:394-422`（match_atoms：symptom 精确命中 score≥3 或 ≥2 keyword 命中）＋`planner.py:142-144`（DEFAULT_INDEX=round3-语料库-20261212/index.json） | 法律条文（代码契约） |
| CUT-C2 | 飞行链必须按序过每一引擎面，且**宿主发射是唯一引擎外动作**——引擎不能自发射（registered, not hidden），任何自发射执行＝伪造＝仪式无效 | `zcode_bridge.py:45-53`（Honest boundary 正典）＋`wrapper-template.dwf.ts:6-11`（HONEST BOUNDARY 注记）＋ADJ-C17/ADJ-C18（第三 carrier 形＋结算货币） | 历史判例（裁决卷） |
| CUT-C3 | 每步验收必须是机械判读（rc／字节形／键集／状态注册表），禁主观绿；任何证不出的成员 fail-loud | `rwf_orchestrator.py:490-536`（回执严格三键吞噬）＋`zcode_bridge.py:694-708`（挥发性/结构/ASCII 屏）＋cw-ci-sop 禁忌 4（假绿五变体族谱——绿判必须四件套）＋ADJ-C30（同盘面一致态齐证） | 历史判例＋误差经济学（假绿比红更贵：mu-gap 卡 :44 zb22 wound_closed=true 虚报＝1847 件 115M 返工） |
| CUT-C4 | 通道政策必须把默认与例外做成机械可核对项——默认带正典锚，六例外各带 id/criterion/source_ref/hints，匹配命中逐条 recorded | `task_intake.py:219-262`（SIX_EXCEPTION_CHECKS 六条原文）＋`task_intake.py:506-530`（build_channel：零 LLM 装配）＋workflow-mode.jsonl:1（WFM-R3-01 默认）＋:2（WFM-R3-02 例外判据·md5 b6105232b0df148088aef4dbf68d2444） | 法律条文（正典原子） |
| CUT-C5 | 升级/人章类必须**只从已裁决世系**取——26 统一判据（ADJ-C01..C37）＋T2 施行细则 HP1/HP2＋loop_contract，禁新铸类 | `derivations/ADJUDICATION-orchestration.md` §2/§4/§5（26 判据全 held·T2 终审·decision.json 键形）＋`rwf_orchestrator.py:848-876`（阀/墙族）＋`prm_close.py:96-100`（判定词表） | 历史判例（裁决世系） |
| CUT-C6 | 仪式必须可重放——同字节入→同判词出；journal 只追加·resume=replay·同 sha 异判词＝红；collect 按内容 sha 结算零重行 | `rwf_orchestrator.py:87-98, 249-308`（Journal 契约＋OR-C9-REPLAY-DIVERGE）＋`zcode_bridge.py:1115-1124`（input_state_digest）＋ADJ-C19 | 法律条文（代码契约） |

六判据全为**先铸判据**；§6 逐项评估行引用本表 id；§7 结论只做判据自然读出。

---

## §2 演示任务卡（判例级小件·真·机械·index-covered）

### 2.1 卡片正形（本席铸定·CARD_KEYS 严格形）

```json
{
  "task_id": "cutover-posvec-1",
  "goal": "给 engine/rwf_spec.py 补一个 spec 正形自检向量",
  "symptoms": ["修复稿要不要重跑机械电池"],
  "symptoms_note": "exact-match symptom of index atom x3-r05 (修复波/红队/机械电池类)",
  "keywords": ["机械电池", "正形向量"],
  "artifact_types": ["A"],
  "read_paths": ["D:/ComplexAnalysis/rocqwash/engine/rwf_spec.py"],
  "ts_kind": "first-local-timestamped-event"
}
```

（`symptoms_note` 仅本文注记，落盘卡 JSON 不携带——CARD_KEYS=`(task_id, goal, symptoms, keywords, text, artifact_types, read_paths, budget, ts_kind, channel_hints)`，`task_intake.py:167-170` 实读。）

### 2.2 covered 判定（本席当轮实跑·真机器非转抄）

```
命令: python -I -c "...import planner; atoms=planner.lookup_surface(); print(match_atoms(card, atoms))"
输出: lookup surface atoms: 14
      [{"id": "x3-r05", "origin": "index", "score": 3,
        "symptom_hits": ["修复稿要不要重跑机械电池"], "keyword_hits": []}]
      COVERED: True
      rule: planner-coverage/1
```

- 判读: symptom 精确命中 1 条 → score=3 ≥ 3 → **covered 成立**（`planner.py:420-421` 判据式）。lookup surface＝index documents category=routing 全 14 条（x3-r01..x3-r06＋RT-01..RT-08·本席 python -I 实数）∪ sediment 流（现空）。
- 真性: 同类判例已真跑过一次——`demo/card-spec-negvec.json`（负形向量）→ x3-r05 → 席位实改 `rwf_spec.py:745-768`（`_spec_red_vector_malformed`·接线 `:855`）→ 回执包 state=PASS·evidence 逐字（`demo/spool-spec-negvec/demo-spec-negvec-seat.json` 本席实读）。本仪式卡是它的**正形孪生**：补一个「合法 spec validate rc=0」的正形自检向量（v16）。
- 小/机械性: 单文件（rwf_spec.py）单向量增补＋电池复跑；基线＝`python -I rwf_spec.py selftest` → **SELFTEST 15/15 vectors pass rc=0**（本席实跑）；正形向量后预期 16/16 rc0。
- 预算帽: DEFAULT_BUDGET=60（`planner.py:130`）；卡未带 budget → wave.budget=60。

---

## §3 飞行链（六腿·每腿锚与动作）

> 总形: `日常任务卡 → intake → T2 plan → spawn → HOST LAUNCH → spool 回执 → collect 结算 → PRM 收口 → 飞行回执`。六腿对应 ask 点名序；每腿只允许表列动作，表外动作＝仪式无效（CUT-C2）。

| 腿 | 动作（唯一正形） | 执行面与锚 | 宿主参与 |
|----|------------------|-----------|---------|
| L1 计划 | `python -I rwf_orchestrator.py run --task-card <§2.1 卡> [--spool-dir D --plans-dir D --journal-dir D --receipts-dir D]`——intake（第零步四门块＋channel＋ledger 行）→ planner.issue_plan（covered→x3-r05 出计划＋derivation-plan 卷）→ gate 1 `python -I rwf_spec.py validate <plan.json>`（正典 argv·ADJ-X1 定谳：「--spec」旗标形已证伪记拒）→ gate 2 check-atoms | `rwf_orchestrator.py:1015-1092`（run 前 3 段）＋`planner.py:22-26`（gate1 正典 argv）＋`rwf_orchestrator.py:355-386`（validate_plan） | 无 |
| L2 spawn | stage 4b 写 `zcode-bridge-context.json`（strict 五键）→ 子程序 `python -I carriers/zcode_bridge.py spawn <ctx>` → 渲染 `wrapper-<wave>.dwf.ts` 落 spool 根；四占位符各恰一次；挥发性/结构/ASCII 三屏全过才写；16 键席包落 `packets/`；ask 渲染落 `asks/`（ask_sha256 先于 hooks 钉死） | `rwf_orchestrator.py:1109-1165`（stage 4b·注释起 :1109）＋`zcode_bridge.py:629-743`（_substitute+screens+spawn）＋`zcode_bridge.py:519-544`（context_to_packets·paths-not-contents） | 无 |
| L3 **HOST LAUNCH** | **唯一宿主动作**：宿主对 `wrapper-cutover-posvec-1.dwf.ts` 执行 **CreateWorkflow**（GUI/新会话三步正形；编译验证与执行启动是两个能力域——席位可代验证不可代投递）。wrapper 逐席：official subagent ask（携第零步头＋ask 路径）→ 每席一次确定性 writer（`python -I` world.run）落三件：spool 根 `zcode-<seat>-<sha12>.json` 三键包（**state=PASS 若且唯若 ok 且 standards 非空**——第零步法·空 standards＝废单 FAIL）、`results/<seat>.receipt.json`（zcode-seat-result/1）、`prm-feedback.jsonl` 一行九字段 | `zcode_bridge.py:45-53`（registered boundary）＋`wrapper-template.dwf.ts:59-70`（ZEROSTEP 头）＋`:79-93`（writer 契约）＋`:172-180`（stdOk PASS 律）＋`:86-135`（WRITER_PY） | **是（唯一）** |
| L4 spool 回执 | 逐席三键包落 spool 根（`{"seat","state","evidence"}`·state ∈ PASS\|FAIL\|SKIPPED-honest） | `zcode_bridge.py:202`（PACKET_KEYS）＋`:434-487`（read_spool） | 无（wrapper 已写毕） |
| L5 collect 结算 | orchestrator ingest（spool 根 *.json 逐一严格三键吞噬·伪造形＝红永不吞）＋bridge collect（内容 sha256 幂等结算入 `_zcode_bridge_ledger.jsonl`·settled_seats/missing_seats 逐席点名·re-collect 零重行） | `rwf_orchestrator.py:490-536`（ingest_receipts）＋`zcode_bridge.py:936-1023`（collect·:989-1002 settled/missing） | 无 |
| L6 PRM 收口 | prm_close.adjudicate 对飞行回执跑五点链 pack→(盲评)→route→score→ledger，任一 face rc≠0 fail-loud 携原话 stderr；空回执＝honest skipped-honest 永不虚判；飞行回执（八节 md）落 `receipts/<task_id>.receipt.md`·journal settle `prm.close` | `rwf_orchestrator.py:904-942`（run_prm_close）＋`prm_close.py:5-19`（五点链）＋`:36-40`（空回执 skip）＋`rwf_orchestrator.py:1003-1012`（八节回执）＋`:1254-1267`（verdict/exit 码） | 无 |

**两遍正形与单遍紧缩形**（CUT-C6 重放咬合）：宿主发射在 L2 之后才可能发生，故一般形＝**两遍**——第一遍（派发腿）跑到 L2 收（回执空→PRM honest skip）；宿主 L3 发射；第二遍（结算腿）同命令重入：journal 同 sha 行重放（零重行·OR-C9-REPLAY-DIVERGE 守门）、wrapper 重渲染字节全同（`wrapper_preexisting=True`·PH-C9-WRAPPER-CONFLICT 守门）、ingest 吞到真包、loop 过闸、PRM 收口。判例紧缩形：`demo-spec-negvec` 单遍 run 内宿主发射在窗内完成（`demo/receipts/demo-spec-negvec.receipt.md` §5 state=PASS 包被同 run 吞·本席实读）。两形等价，皆合法；**缺 L3 而回执在＝伪造嫌疑，须溯源**（wrapper 的 writer 是回执唯一合法写手）。

---

## §4 验收判据（A0–A7·每步机械判读）

| id | 步 | 判读（机械·全过才过） | 证面 |
|----|----|----------------------|------|
| A0 | 预飞电池 | `python -I rwf_spec.py selftest` rc0；`python -I carriers/zcode_bridge.py selftest` rc0；`python -I orchestrator/planner.py selftest` rc0 | 本席实跑：**15/15 rc0 ／ 12/12 rc0 ／ PASS rc0**（§8.1） |
| A1 | **plan validated**（L1） | gate1 rc=0（正典 argv `validate <plan.json>`）；gate2 green 且 cites=`{"route-and-execute": ["x3-r05"]}`；plan class=`covered`；journal settle `0.intake`/`0.plan`/`0.validate` 三行；derivation-plan 卷落且 matched-atoms 表列 x3-r05 score=3 | 飞行回执 §2 ＋ `demo/derivations/derivation-plan-demo-spec-negvec.md` 同构判例（:39-43 同表） |
| A2 | **wrapper structurally clean**（L2–L3） | spawn rc0＋GREEN 行；`wrapper-cutover-posvec-1.dwf.ts` 存在；`grep -c "@@"`＝**0**；模板四占位符各恰一次（v12 契约）；挥发性（20xxxxxx/dwfrun-/run#xxxx/round-N）/结构（import/export/Date.now/Math.random/require/process/fs./fetch/world.run("test")/奇引号）零命中；ASCII 纯；包 16 键严；ask_sha256 在包且 hooks 前钉死 | `zcode_bridge.py selftest` v02/v04/v05/v12 已证屏活；飞行时对真产物复跑同屏 |
| A3 | 宿主发射留痕（L3） | CreateWorkflow 投递发生在引擎外（引擎侧唯一凭证＝spawn 返回路径）；每席首回复第零步 typed 申报在场（缺/空 standards＝state FAIL·废单）；`wrapper receipt` md 尾行 boundary 声明在（"the engine cannot self-launch it"） | `wrapper-template.dwf.ts:194-209`（receipt body）＋ADJ-C15 |
| A4 | **receipts settled**（L4–L5） | 每席三键包 strict；state ∈ 注册表；`settled_seats`＝计划席全集·`missing_seats=[]`；重吞幂等（`new_ingested=0`·`settled_skipped=N`）；PRM 反馈行回流恰一次（appended=1 再 kept=1）；已知良性红**如实记账不静默**（见 §9.3 OR-C7-RECEIPT-SHAPE 判例） | 飞行回执 §5＋§8·`zcode_bridge.py:1489-1505`（v06 判例：settled=2→recollect 0） |
| A5 | loop 绿（闸腿） | 计划闸集（atom-reference-check）同轮盘面一致态齐绿（`green=True rounds≤3 cap=3`·compile=False 类 rc 判读）；阀未响/响了随行如实 | 飞行回执 §4＋ADJ-C30/C31/C32 |
| A6 | **PRM row appended**（L6） | prm status=`adjudicated`（结算腿回执非空时禁 skip）；pack_md5＋ledger 行 id（`PRM-planner-cutover-posvec-1-<sha8>` 形）＋route/score 在卷；journal `prm.close` settle 行；反馈行落 `<journal>/<task>.feedback.jsonl`；**回执总判词 GREEN＝loop 绿 ∧ 无种子负例硬红 ∧ prm ∈ {adjudicated, skipped-honest}** | `rwf_orchestrator.py:1254-1257`（GREEN 合取式）＋`demo/receipts/demo-spec-negvec.receipt.md` §7 判例（pack_md5=1f68…·ledger_id=PRM-planner-demo-spec-negvec-0-9bb54ba5·verdict=pending） |
| A7 | 政策文书落位 | `DEFAULT-CHANNEL.md` 以 §5 内容块逐字落位（落位写手＝切换执行席·本规格席写域不含之）；六例外逐条带 source_ref；升级/人章类与裁决世系逐条对得上号 | §5 全文块＋CUT-C4/C5 |

**仪式成立判据（总）**: A0–A7 全过＝「日常任务切 rwf」被证明——证明语义＝演示类被真查表面机械覆盖（CUT-C1）＋全链零伪造执行（CUT-C2/A3）＋每步机械绿（CUT-C3）＋政策默认与例外可机核（CUT-C4）＋类目全部溯源裁决世系（CUT-C5）＋全程可重放（CUT-C6）。任一步红＝仪式红·fail-loud 登记·**禁降级换绿**（cw-ci-sop 禁忌 12）。

---

## §5 DEFAULT-CHANNEL.md 政策文书内容（全文块·落位件逐字照此）

> 落位提案路径 `D:/ComplexAnalysis/rocqwash/engine/DEFAULT-CHANNEL.md`（引擎面政策件·与 README 同级）；本规格席写域仅 cutover/，落位属切换执行席动作（A7）。内容块正形如下（全 ASCII 语域·机器面律）：

```markdown
# DEFAULT-CHANNEL -- daily-task dispatch policy (rwf default)

Status: policy canon for daily-task routing. Assembled data, zero LLM.
Basis: workflow-mode.jsonl WFM-R3-01 (default channel is the workflow form;
user order 20261028: workflow form, not subagent-seat mode; explicit
workflow means CreateWorkflow, Agent substitution forbidden) + the
adjudicated orchestration lineages (engine/orchestrator/derivations/
ADJUDICATION-orchestration.md: plan tier T2 accepted, 26 criteria held)
+ engine registration state (plugins/registry.json: before_intake=
task_intake.py, receipt_adjudicator=prm_close.py).

## 1. Default

A daily task rides the rwf orchestrated chain by default:

    task card -> intake (task_intake.py: zeroth-step four-gate block +
    channel + ledger row) -> T2 plan (planner.py: covered class -> plan
    from matched routing atoms; uncovered -> gap-born draft + GAP row)
    -> zcode_bridge spawn (16-key seat packets + rendered asks + wrapper)
    -> HOST LAUNCH (CreateWorkflow on the emitted .dwf.ts; the only
    host-side act -- the engine cannot self-launch, registered boundary)
    -> spool receipt packets -> collect settled (content-sha idempotent)
    -> PRM close (five-point chain on the flight receipt) -> receipt.

The rwf chain refines the workflow mandate; it does not replace it: its
terminal act IS a CreateWorkflow launch of the host-launched wrapper.
Settlement currency is the spool packet {seat, state, evidence}; a
receipt is never fabricated; an unreachable seat is SKIPPED-honest.

## 2. Six exception checks (route around the default only on a hit)

Verbatim from task_intake.py SIX_EXCEPTION_CHECKS (:219-262); the
channel block records id / criterion / source_ref / matched /
matched_on per check; hints match card text tokens and channel_hints
(case-folded):

  EXC-1  single-point Q&A / single-leaf one-shot hit -> direct dispatch
         without a workflow.  [WFM-R3-02; dispatch preference :143/:39]
  EXC-2  pure-verdict free-seat work -> free-pool direct dispatch.
         [WFM-R3-02 title; :45/:68]
  EXC-3  receiver-environment form -> no local launch; ship the
         env-shaped install lines instead.  [WFM-R3-02; mu-gap card :32]
  EXC-4  resumable in-flight work -> resume, not rebuild.
         [WFM-R3-02; :70/:86]
  EXC-5  probe-grade mechanical work -> direct zero-model execution
         (world.run / slow channel).  [WFM-R3-02; :99]
  EXC-6  SIXTH CHECK UNREGISTERED: the ruling header counts six while
         the corpus ask names five; no on-disk canonical text exists
         (GAP-[ROUND3], workflow-mode.jsonl WFM-R3-02). This check can
         never match until a canonical text lands.

Adjudication: the dispatcher owns the final route call; the proposal is
assembled data; the route lands on the task_ledger row (idempotent
seen-set contract). Not-an-exception: engine work on the rwf faces
themselves (validators, self-test vectors) is normal rwf-class work
when it rides a task card (precedents: demo-spec-negvec, cutover-posvec-1).

## 3. Escalation classes (adjudicated lineages only; no new classes)

  ESC-1  loop escalation valve: 2 consecutive same-target failures ->
         dispatcher recipe with the three elements (what_broke /
         evidence_path / fixes_attempted); the valve fires inside the
         cap.  [ADJ-C32; rwf_orchestrator.py:848-863]
  ESC-2  round cap 3 exhausted -> OR-E-LOOP-CAP, run red; the cap is a
         budget bound, not a blind-retry license.  [ADJ-C31;
         rwf_orchestrator.py:1207-1209]
  ESC-3  wall family: the same error fingerprint on a second target ->
         change-layer short-circuit before further rounds.
         [rwf_orchestrator.py:864-876]
  ESC-4  judge-face hard red: a judge MATCH on any dispatcher-seeded
         negative = OR-E-NEGATIVE-MATCH, no downgrade.  [ADJ-C35;
         rwf_orchestrator.py:990-995]
  ESC-5  planner red (schema or atom-reference) -> refusal per T1; the
         T2 failure branch is never weaker than T1.  [planner.py:96-101]
  ESC-6  PRM chain red -> OR-F-PRM-CHAIN, fail loud with the face's
         verbatim stderr.  [rwf_orchestrator.py:938-942]

A hard-gate red is never traded for a surface green (downgrade banned;
green enters only by clearing the cause).

## 4. Human-stamp classes (HP; the only human-gated points)

  HP1  GAP-[PLAN]-[n]: an uncovered task class takes the gap-born
       schema-bound draft + one registered GAP row (append-only); a
       green close + accepted adjudication promotes exactly one
       sediment atom.  [ADJUDICATION s4 T2 detail; planner.py:68-80]
  HP2  canonical rebuild of the lookup surface: sediment fragments are
       citable immediately; rebuilding the served index canon goes
       through the standing audit = human review.  [ADJUDICATION s4]
  HP3  route-call veto: the channel proposal is advisory; the
       dispatcher's final route call (including any exception
       invocation) is the human-stamped act of record.  [task_intake.py
       CHANNEL_NOTE]

## 5. Replay law

Same card bytes + index bytes + sediment bytes + registry bytes yield
byte-identical artifacts; journals are append-only with replay-verdict
divergence as a red; collect settles by content sha with zero re-rows.
[planner.py:89-93; rwf_orchestrator.py:87-98; zcode_bridge.py:100-103]
```

---

## §6 逐项评估行（引用 §1 判据·两方并录处并录）

| # | 评估项 | 判据 | 评估（本席实测） | 判词 |
|---|--------|------|------------------|------|
| 1 | 演示卡 index-covered | CUT-C1 | `planner.match_atoms` 真机器实跑：14 原子查表面·x3-r05 score=3·COVERED=True·rule=planner-coverage/1（§2.2） | held |
| 2 | 演示卡小/真/机械 | CUT-C1 | 单文件单向量；基线 selftest 15/15 rc0 本席实跑；负形孪生判例已真执行（demo 席包 evidence 逐字·rwf_spec.py:745-768） | held |
| 3 | 飞行链零自发射 | CUT-C2 | 全链唯一宿主动作＝L3 CreateWorkflow；引擎侧 spawn 只落路径（zcode_bridge.py:45-53·wrapper-template:6-11 两面正典同文） | held |
| 4 | 每步机械验收 | CUT-C3 | §4 A0–A7 全部 rc/键集/状态注册表判读；无主观绿位；绿判总式＝三合取（rwf_orchestrator.py:1254-1257） | held |
| 5 | 默认+六例外可机核 | CUT-C4 | §5 §1/§2 逐字取 WFM-R3-01/R3-02＋task_intake.py:219-262 六条原文（各带 source_ref）；EXC-6 永不匹配如实声明 | held |
| 6 | 升级/人章类溯源世系 | CUT-C5 | §5 §3/§4 六 ESC＋三 HP 全部带 ADJ 判据 id 或代码锚；零新铸类 | held |
| 7 | 仪式可重放 | CUT-C6 | 两遍正形依 journal 重放（OR-C9 守门）＋wrapper 字节幂等（PH-C9 守门）＋collect 内容 sha 结算（v06 判例）；同字节→同判词 | held |
| 8 | 已知良性红不静默 | CUT-C3 | demo 判例 §8:50：spool 根 `zcode-bridge-context.json` 被 ingest 屏判 OR-C7-RECEIPT-SHAPE（context 文件非回执形）——记录在案、run 仍 GREEN；仪式按 A4「如实记账」执行，并落 missing-feature 反馈候选（§9.3） | held（两方并录：屏判红是 fail-loud 正确行为 ／ context 落位在 spool 根是引擎面布局债·修法属引擎席非本席） |
| 9 | 分歧判据合并 | 宪法纪律 | 本卷无席间分歧输入（单席规格席）；判据冲突按裁决序机械合并：引擎代码面 > 裁决卷散文（P1·ADJUDICATION §1）——如 ADJ-X1 argv 形已按代码定谳，本卷直接沿用乙形 | held |

---

## §7 结论（判据自然读出·零跳步）

1. 由评估行 1–2（CUT-C1 held）：**演示任务卡成立**——`cutover-posvec-1`（给 engine/rwf_spec.py 补一个 spec 正形自检向量）在真查表面上机械 covered（x3-r05·score=3），小、真、机械，且有负形孪生真执行判例背书。
2. 由评估行 3–4（CUT-C2/C3 held）：**飞行链六腿成立**——`rwf orchestrator plan → zcode_bridge spawn → HOST LAUNCH（唯一宿主动作）→ spool receipts → collect settled → PRM close on the flight receipt`，每腿带 A 级机械验收（A1 plan validated／A2 wrapper structurally clean／A4 receipts settled／A6 PRM row appended）。
3. 由评估行 5–6（CUT-C4/C5 held）：**政策文书内容成立**——§5 全文块＝rwf 默认（WFM-R3-01 正典）＋六例外逐条（EXC-1..EXC-6·source_ref 在卷·第六条永不匹配如实）＋升级六类＋人章三类，全部溯源已裁决世系（ADJ-C 系列＋T2 施行细则 HP1/HP2）。
4. 由评估行 7（CUT-C6 held）：**仪式可重放**——两遍正形（派发腿/结算腿）由 journal 重放与 wrapper 字节幂等承载；单遍紧缩形有 demo 判例。
5. ∴ 「日常任务切 rwf」的**证明**＝按 §3 六腿对 §2 演示卡跑出 A0–A7 全绿＋§5 内容块逐字落位 `DEFAULT-CHANNEL.md`。飞行回执（八节 md）＋PRM ledger 行＝交付证据面；缺任一 A＝仪式红·如实登记·禁降级换绿。

---

## §8 本席实跑命令与输出（全部当轮实跑）

| # | 命令（逐字） | 输出 |
|---|--------------|------|
| 1 | `ls /d/ComplexAnalysis/rocqwash/engine/templates/wrapper-template.dwf.ts 2>/dev/null && grep -c "@@" ...`（ask 点名首命令·原样） | 文件在；`4`（四占位符行·与 v12 契约咬合） |
| 2 | `ls "C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/" \| grep -i "mu-gap"` | `mu-gap-verdict-20261210.md` |
| 3 | `python -I -c`（planner.match_atoms 对 §2.1 卡 vs 真查表面） | `lookup surface atoms: 14`；`[{"id": "x3-r05", "origin": "index", "score": 3, "symptom_hits": ["修复稿要不要重跑机械电池"], "keyword_hits": []}]`；`COVERED: True`；`rule: planner-coverage/1` |
| 4 | `cd /d/ComplexAnalysis/rocqwash/engine && python -I rwf_spec.py selftest`（尾 3 行） | `PASS v15 ...`＋`SELFTEST 15/15 vectors pass`＋`rc=0` |
| 5 | `cd /d/ComplexAnalysis/rocqwash/engine && python -I carriers/zcode_bridge.py selftest`（尾 2 行） | `PASS v12 template carries each placeholder once...`＋`SELFTEST 12/12 vectors pass`＋`rc=0` |
| 6 | `cd /d/ComplexAnalysis/rocqwash/engine && python -I orchestrator/planner.py selftest`（尾 2 行） | `PASS t06 determinism...`＋`planner selftest: PASS`＋`rc=0` |
| 7 | `python -I -c`（index.json mcp_routing/documents 路由原子枚举） | 14 条 routing 文档（x3-r01..x3-r06＋RT-01..RT-08）·id/keywords 逐条在卷 |
| 8 | `python -I -c`（workflow-mode.jsonl 16 行原子全文） | WFM-R3-01（默认＝工作流形态·:27-29 判例）与 WFM-R3-02（例外判据·五条具名＋第六条 GAP）逐字在卷 |
| 9 | Read：`wrapper-template.dwf.ts` 全文／`rwf_orchestrator.py`（1-1349 行页）／`zcode_bridge.py` 全文／`planner.py`（1-513 行页）／`task_intake.py`（:190-309·:490-649）／`prm_close.py`（:1-120）／`ADJUDICATION-orchestration.md` 全文／demo 四件（card/plan/receipt/derivation）／`_drive_orchestrator.py`／spool-spec-negvec 三件（席包/ask/prm 记录） | 引用锚全部出自上列实读（path:line 见 §1-§5 行内） |

**未实跑（如实）**: 完整切换飞行本身（L1–L6 对 cutover-posvec-1 的两遍真跑）——本席为规格席·写域仅 cutover/·飞行执行属切换执行席（A0–A7 是它当轮要跑的判读·其中 A0 三电池本席已代验在 §8.4-6）；`task_intake.py` / `rwf_run.py` selftest 未跑（不在本席链路判定面内·如实记未跑）。

---

## §9 诚实边界（开放债与已知良性红·零代清）

1. **GAP-SPAWN-R2**（result_schema_ref 仅形检·机械校验未实现）与 **GAP-SPAWN-WIRE / GAP-SPAWN-ASYNC / GAP-SPAWN-FACES-DEPLOY**（PRM faces 正典路径＝部署值 `PRM-发行包-20261212/faces`）——自裁决卷 §8.3 携入·零新增零代清；飞行 L6 收口时 faces 定装须指正典路径。
2. **EXC-6 第六例外判据无盘面正典**（GAP-[ROUND3]）——政策文书如实声明「永不匹配直到正典落盘」；清偿＝正典文落盘票·非本席。
3. **OR-C7-RECEIPT-SHAPE 良性红判例**（demo 回执 §8:50）：`zcode-bridge-context.json` 落 spool 根被回执屏判红——两方并录：屏判红＝fail-loud 正确行为（禁吞证）；布局债＝context 宜落 `packets/` 下（引擎席 missing-feature 候选·随飞行反馈行回流）。仪式执行席遇此红按 A4「如实记账·不静默」处置，不得改引擎代码消红（写域与回归义务）。
4. **阈值诚实**: 轮帽 3／阀两败／墙族 ≥2 代／候选帽 8 均为回归经验值引用（ADJUDICATION §8.4）——用前按现行盘面核对。
5. **本席未调用任何 PRM/MCP face**（§10）·未注册钩子·未改宿主设置（无 bak 义务）·未推岸（无 commit/PR 动作）。

---

## §10 PRM 反馈行（本波如实）

本波（切换仪式规格席）零 PRM/MCP face 调用——全部工作为文件实读＋`python -I` 机械实勘（§8 九项）＋技能装载（§0）。落反馈行数＝**0**（如实·禁虚铸；ADJ-C22「零调用＝零行如实」）。后续切换执行席跑飞行链时，每次 face 调用（validator gate L0-mechanical／prm 四 face／blind-judge）按九字段五类随执行卷回流（`rwf_orchestrator.py:315-348` FeedbackSink·`wrapper-template.dwf.ts:117-133` wrapper 行）。

——铸毕 2026-12-12·切换仪式规格席·判据 6/6 held·演示卡 COVERED 实证·飞行链六腿＋验收 A0–A7＋政策全文块交付
