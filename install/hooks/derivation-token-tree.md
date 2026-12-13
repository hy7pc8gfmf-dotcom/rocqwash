# derivation-token-tree.md — #token 树形式化推导卷

- 席位：token树推导席 · 波次 round3 · 日期 2026-12-12
- 写域：`D:/ComplexAnalysis/rocqwash/install/hooks/`（本卷为该域唯一新件）
- bak 先行检查：目标目录铸前为空盘（`ls -la` 实证 0 件）→ 无旧件可 bak，如实登记
- 基线：RT-PRESENT（不落 RT-MISS 降级路，见 §0）

## 第零步申报

第零步：已载技能＋已读卡。

- **skillsLoaded**：cw-heavy-piece-joint（全文）＋ cw-ci-sop（全文）
- **cardsRead**：`mu-gap-verdict-20261210.md`（点名卡·全文）＋ `atoms/routing.jsonl`（8 原子全文）＋ `_receipt/spec.json` ＋ `_receipt/receipt.md`
- **standards**：形式化推导纪律（判据表先铸后判·判据行并录·推导卷即裁决卷）＋ 脚本纪律（本卷零脚本·零网络·零 .v；计数复核走 `python -I` 纯 stdlib·见 §0 附录）＋ PRM 反馈律（本波 MCP/PRM 调用 0 次·如实记 §8）

## §0 RT 判据：路由原子在盘

首动作（照 ask 逐字执行）：

```
wc -l "D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/atoms/routing.jsonl" 2>/dev/null; head -3 "D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/atoms/routing.jsonl" 2>/dev/null
```

输出：`8 D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/atoms/routing.jsonl` ＋ RT-01/RT-02/RT-03 三行实文。

→ routing 原子 8 条在盘（RT-01..RT-08 全文已读）→ **走原子基线**，RT-MISS 分支不触发。

诚实承继：8 原子的 `source_path` 均标「round1-2-discussion（协调讨论第1-2轮已裁决路由表·逐字纪要未寻获·裁决出处如实标注）」——本卷承继同一诚实标注：裁决讨论正本=会话内，盘面无逐字纪要。候选种子（#live/#clean/#audit/#transcribe/#dispatch/#heavy）=ask 本身给出的已裁决讨论材料。

### §0 附录：计数机械复核（纯 stdlib · `python -I` · 零网络）

命令与输出（实跑）：

```
$ python -I -c '...counts...cap=16...'   # 全文见执行记录
audit 5 PASS
clean 6 PASS
dispatch 9 PASS
heavy-build 16 PASS
heavy-parent 41 FAIL
heavy-plan 8 PASS
heavy-verify 16 PASS
live 12 PASS
transcribe 3 PASS
```

## §1 判据表（先铸后判·每条带依据锚·优先级预定义禁临场裁）

| # | 判据 | 机械定义 | 依据锚（历史判例 / 误差经济学 / 可逆性） | 优先级 |
|---|---|---|---|---|
| P1 | **C-demand** | 子图含 ≥1 条 routing 原子，或 pinned 讨论路由 | 锚A：`routing.jsonl` 8 原子实文（本卷 §0 wc=8 实证）；锚B：原子 source_path=round1-2-discussion 裁决路由（纪要未寻获·如实标注）。误差经济学：无需求 token 占路由槽与缓存键（WFM-R3-09 纪律串版本冻结——多一串多一份断链面·INDEX.md:275）。可逆性：拒收无需求 token 零成本可逆 | 1（入门闸） |
| P2 | **C-blast** | 子图步数 ≤ 帽 **16**（含帽通过；**严格大于**才强制拆分——ask 原文「exceeds the blast cap」） | 锚A：ask 铸定预算帽 16；锚B：WFM-R3-14 名义并发和 ≤8-12（workflow-dispatch-preference 正典·INDEX.md:280）；锚C：mu-gap 卡两门下探 16 并发帽实跑判例（a7269fdb/e5b114f4·20261211 在卷）。误差经济学：高估→过度拆分多付路由跳；低估→预算击穿（35.2M tokens amend 插队断链尸检·INDEX.md:198）。可逆性：拆分可逆（子并回父），超帽不可逆（预算已烧） | 2（预算硬闸·**唯一强制拆分触发器**） |
| P3 | **C-closure** | 能端到端完成一个有意义单元（触发→判读→落账闭环） | 锚A：8 原子 summary 均「默认→例外」闭环形（RT-01..08 实文）；锚B：PRM 五点链 pack→盲评→release→score→ledger 五段具名（mu-gap 卡 :30）；锚C：cw-ci-sop §0 三段式总图（段一→段二→段三·出口判据齐·不可跳跃）。误差经济学：无闭环 token 触发后半途悬置＝盯守负担（WFM-R3-15 盯守期不空盯·INDEX.md:281）。可逆性：半成品 token 可后补接线＝可逆 | 3 |
| P4 | **C-nonredundancy** | 子图不被另一 token 覆盖（各 token 步数集两两不相交·并集=原子全覆盖） | 锚A：8 原子症候词表两两不相交（symptoms 字段实文逐对核对·见 §3 配对表）；锚B：lane 边界表硬钉先例「协同点=供给/定价接口而非重叠票」（mu-gap 卡 :42·ZT21/ZB22 判例·mu 卡四回传段 8ec04cfc 等四行接受账在卷）。误差经济学：重叠 token＝同症候双触发双付费（同 INDEX.md:198 断链经济学）。可逆性：合并重叠 token 可逆 | 4 |
| P5 | **C-economy** | 触发层默认席类的免费席族比例记账；**同 lane 存在更贱适用席族而默认取贵者=FAIL**；无更贱适用族=PASS（比例 0 如实记） | 锚A：RT-07 免费席族优先·积分节约（Start Plan 路由·routing.jsonl:7 实文）；锚B：RT-08 free-transcribe Start Plan 免费席（routing.jsonl:8）；锚C：WFM-R3-15 积分节约七令（INDEX.md:281）＋ econ-silent-window-1801 卡。误差经济学：免费席比例直接换算积分节约。可逆性：席类重指可逆 | 5（记账·同分裁决用） |

**合并规则（预定义·禁临场裁）**：两席结论异→判据行并录→按 P1→P5 序裁；上位判据分歧未决不下移。

**计数规则 R2（判定前铸定·全程唯一口径）**：子图步数 = 该 token 名下路由原子 summary 所载「最大端到端单元」内的具名机械步计数——具名工具调用=1 步；具名独立判定件（八判据/六项红线/逐叶四证/判死双检等各自出 PASS/FAIL 者）按具名数计；决策树按具名节点计；同名去重；分类输出（如四类分诊）不逐类计。

## §3 候选→原子配对（唯一完全匹配·零重叠零孤儿）

| 候选 | 原子 | 配对依据（原子 title 词面） |
|---|---|---|
| #live | RT-01 | 「路由·CI 相关症状→ci_triage/sentinel_status/pushci_status」——在飞盯守/推窗=live 面 |
| #clean | RT-07 | 「路由·语域清洗→free-english/free-tenpoint」——清洗=clean 面 |
| #audit | RT-05 | 「路由·回执/交付验收→PRM 五点链」——验收判读=audit 面 |
| #transcribe | RT-08 | 「路由·机算转录→free-transcribe」 |
| #dispatch | RT-06 | 「路由·外派→cw-wf-dispatch 铸包七步」 |
| #heavy | RT-02＋RT-03＋RT-04 | 「编译慢/红」「修复阻塞」「重件拆分/Z 绕行」——重件族三原子并一候选 |

配对性质：8/8 原子全覆盖·6 候选零重叠零孤儿（P4 预检通过）。

## §4 逐 token 评估行（判据行逐条·禁主观跳步）

### #live（RT-01）
- **C-demand: PASS** — RT-01 在盘（routing.jsonl:1·wc=8 实证）。
- **C-closure: PASS** — 症状→ci_triage 四类分诊→处置→六项红线验收→sentinel/pushci 盯守确证；summary 载「默认＋例外（超30s走 tasks 异步票据）」闭环形。
- **C-blast: PASS — 12 ≤ 16**（ci_triage 1＋sentinel_status 1＋pushci_status 1＋tasks_create/status/result 3＋cw-ci-sop 六项红线验收 6；R2 口径只数 summary 载明单元）。
- **C-nonredundancy: PASS** — CI 盯守词面为其独有；他五候选步集与不相交。
- **C-economy: PASS(vacuous·比例 0 记账)** — CI 运维 lane 无免费席族在卷（免费族仅 RT-07/RT-08 两 lane）→无更贱适用族。
→ **ACCEPT（叶·不拆：C-blast 未超帽·拆分非强制）**

### #clean（RT-07）
- **C-demand: PASS** — RT-07 在盘（routing.jsonl:7）。
- **C-closure: PASS** — 免费席产建议稿＋自查账→机检 ai_flavor/norm_lint/gate4→落案权归主会话；闭环形（含例外条款）。
- **C-blast: PASS — 6 ≤ 16**（建议稿 1＋自查账 1＋ai_flavor_detect 1＋ai_flavor_apply_plan 1＋norm_lint 1＋gate4_comment_guard 1）。
- **C-nonredundancy: PASS** — 语域清洗词面独有。
- **C-economy: PASS（树内最强·2/2 免费席）** — 默认席类=free-english/free-tenpoint 双免费（Start Plan 路由实文）。
→ **ACCEPT（叶）**

### #audit（RT-05）
- **C-demand: PASS** — RT-05 在盘（routing.jsonl:5）。
- **C-closure: PASS** — PRM 五点链 pack→盲评→release→score→ledger 五段具名（mu-gap 卡 :30 实文）＝端到端验收单元；例外条款在卷（:22 INSUFFICIENT 禁 MATCH·:44 wound_closed 虚报拒收判例）。
- **C-blast: PASS — 5 ≤ 16**（五点链五段）。
- **C-nonredundancy: PASS** — 回执/验收词面独有。
- **C-economy: PASS(vacuous·0)** — 判读席无免费族。
- 诚实注记：RT-05 keywords 自载「盲评=judge face 工具名未钉」——已知缺口·不影响五段计数。
→ **ACCEPT（叶）**

### #transcribe（RT-08）
- **C-demand: PASS** — RT-08 在盘（routing.jsonl:8）。
- **C-closure: PASS** — Fraction 机算→coqc eval 单炮值转录→落账留一行可验形（例外条款引 mu-gap 卡 :24 样本）＝闭环。
- **C-blast: PASS — 3 ≤ 16**（机算 1＋单炮转录 1＋落账 1）。
- **C-nonredundancy: PASS** — 机算转录词面独有。
- **C-economy: PASS（强·1/1 免费席）** — free-transcribe=Start Plan 免费席。
→ **ACCEPT（叶）**

### #dispatch（RT-06）
- **C-demand: PASS** — RT-06 在盘（routing.jsonl:6）。
- **C-closure: PASS** — 铸包七步序（SKILL.md:92 具名）＋P4 修复相＋P5 PRM 反馈相＝铸包到回灌闭环。
- **C-blast: PASS — 9 ≤ 16**（七步 7＋P4 1＋P5 1）。
- **C-nonredundancy: PASS** — 外派/铸包词面独有。
- **C-economy: PASS(vacuous·0)**。
→ **ACCEPT（叶）**

### #heavy（RT-02＋RT-03＋RT-04）
- **C-demand: PASS** — 三原子在盘（routing.jsonl:2/3/4）。
- **C-closure: PASS** — N0→N7 全链（N8 CI 航道按 §6 边界归 #live）。
- **C-blast: **FAIL — 41 > 16****。枚举（R2 口径·同名去重）：实测炉时 1（abl1_4b_compile/rocq_build 同一步骤二工具）＋N0 宪法层 1＋八判据 8＋N2 无配方不铸造 1＋投前三件套 3＋双轨四模式 4＋依赖图四步 4＋叶子化三律 3＋发射序三段 3＋逐叶四证 4＋拆绕四问 4＋判死双检 2＋delta-CPU 判活 1＋终局真验 2（coqchk＋提取双面）＝**41**（`python -I` 复核 FAIL 在卷·§0 附录）。
- **C-nonredundancy: PASS（原子层面）**——三原子互不覆盖；但 P2 已触发强制分解·本体不以单体叶形接受。
- **C-economy: PASS(vacuous·0)**。
→ **本体拒收为叶（FAIL=C-blast）·子图强制分解为三子 token（§5）**

### 强制子 token（ask 规则：子存在 iff 子图全过五判据 ∧ 父子图步数严格超过帽）

#### #heavy-verify（判定/拆绕决策·承 RT-03＋RT-04）
- C-demand: PASS（RT-03:3＋RT-04:4）；C-closure: PASS（症状→拆/绕/判死判活裁决——恰为 RT-03/RT-04 symptoms 词面「要不要拆拆几叶/判死判活」的端到端单元）；**C-blast: PASS — 16 ≤ 16**（N0 1＋八判据 8＋拆绕四问 4＋判死双检 2＋delta-CPU 1）；C-nonredundancy: PASS（判定层步集·与 plan/build 不相交）；C-economy: PASS(vacuous·0)。
→ **ACCEPT**

#### #heavy-plan（投前设计·承 RT-02 前段）
- C-demand: PASS（RT-02:2）；C-closure: PASS（确诊→投前三件套＋双轨四模式选型完成＝双轨白皮书「投前」具名单元·N2 配方闸在内）；**C-blast: PASS — 8 ≤ 16**（N2 1＋三件套 3＋四模式 4）；C-nonredundancy: PASS；C-economy: PASS(vacuous·0)。
→ **ACCEPT**

#### #heavy-build（施工与门闸·承 RT-02 后段）
- C-demand: PASS（RT-02:2）；C-closure: PASS（依赖图→逐叶绿→终局真验＝certs 役样例形·heavy-piece-joint §七.1）；**C-blast: PASS — 16 ≤ 16**（依赖图四步 4＋叶子化三律 3＋发射三段 3＋逐叶四证 4＋终局真验 2）；C-nonredundancy: PASS；C-economy: PASS(vacuous·0)。
→ **ACCEPT**

孙代检查：heavy-verify=16、heavy-build=16，均**未严格超过**帽→孙代拆分**非强制**（P2 含帽口径·ask 原文「exceeds」）——停止下探。

## §5 树形结论

```
root (#token tree)
├── #live        [leaf·ACCEPT]              ← RT-01            (12 ≤ 16)
├── #clean       [leaf·ACCEPT]              ← RT-07            (6 ≤ 16 · economy 2/2 free)
├── #audit       [leaf·ACCEPT]              ← RT-05            (5 ≤ 16)
├── #transcribe  [leaf·ACCEPT]              ← RT-08            (3 ≤ 16 · economy 1/1 free)
├── #dispatch    [leaf·ACCEPT]              ← RT-06            (9 ≤ 16)
└── #heavy       [route face·本体拒叶]      ← RT-02+03+04      (41 > 16 → P2 强制分解)
    ├── #heavy-verify   [ACCEPT]  ← RT-03+RT-04  (16 ≤ 16)
    ├── #heavy-plan     [ACCEPT]  ← RT-02        (8 ≤ 16)
    └── #heavy-build    [ACCEPT]  ← RT-02        (16 ≤ 16)
```

**Rejected（含失败判据名）**：
1. `#heavy-as-leaf`（单体不拆形）——**FAIL C-blast**（41>16·`python -I` 复核 FAIL 实证）。
2. 孙代拆分候选（heavy-verify-*/heavy-build-*）——**FAIL 强制条件**（父=16 未严格超过帽·拆分非强制·P2 含帽口径）——预登记拒收防临场加拆。

其余五候选零拒收。**计数：ACCEPT=8 token 单元 · REJECT=2 候选形。**

## §6 边界与诚实注记

- **N8 CI 航道归属**：N8（基线/早停/帽/并发/回写五件）不计入 #heavy 子图——RT-01 已把 CI 症状路由给 #live（routing.jsonl:1 实文）；边界先例=mu-gap 卡 :42 lane 边界表（协同点=供给接口非重叠票）。异席若把 N8 留 heavy：41+5=46>帽·拆分结论方向不变（判据行并录）。
- **#audit 工具缺口**：盲评 judge face 工具名未钉（RT-05 keywords 实文）——已知缺口如实记·不影响五段计数。
- **所改文件面**：写域 hooks/ 铸前为空盘（`ls -la` 实证 0 件）→ 无既有改动文件可读；本卷=唯一新件。
- **裁决纪要**：round1-2-discussion 逐字纪要未寻获（8 原子 source_path 如实标注·本卷承继）。

## §7 不适用登记（heavy-piece-joint §六 零豁免力·禁默不作声）

- `verify_vo`：不适用（本票零 .v·零 vo 门闸）。
- `numeric_probe`：不适用（计数为整数枚举·已以 `python -I` 纯 stdlib 复核·§0 附录）。
- `exp_append` / `tasks_create`：不适用（推导席无记账腿·记账由派发方执行卷承载）。
- PRM 面（prm_pack/prm_score/prm_ledger/release_chain）：不适用（本卷为推导卷非交付判读票）。

## §8 PRM 反馈律回流行

本波 MCP/PRM 调用 **0 次** → 反馈行 **0 条**（如实·非遗漏）。

## §9 预测冲突（对其他推导席·诚实）

1. **计数粒度**：异席若把具名判定件各计 1 组（八判据=1·四证=1·三段=1·拆绕=1·判死=1·三件套=1·三律=1）→ #heavy≈20 仍>16 → 拆分结论同·仅子代切缝异（并录·按 P2 裁）。
2. **N8 归属**（§6）：异向不翻转结论（46 与 41 均>帽）。
3. **#live 口径**：异席若并入推前闸门四件套＋绿判四件套（12+8=20>16）→ live 强制二拆——本席按 R2 口径（只数原子 summary 载明单元）不并·异口径判据行并录。

合并依 §1 预定义优先级序 P1→P5·禁临场裁。
