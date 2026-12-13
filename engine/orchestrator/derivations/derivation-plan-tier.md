# 波计划生成档位推导卷（derivation-plan-tier）

- 卷 ID: derivation-plan-tier
- 判定日: 20261212
- 判定席: plan-tier derivation seat（形式化定调·max 6 rounds）
- 问题: 波计划（wave-plan）生成取哪个档位——T1 纯查表 / T2 查表先行＋受限规划席＋沉淀 / T3 自由 LLM 规划
- 推导纪律: 判据表先铸（每判据带依据锚）→ 逐候选评估 → 结论＝判据的自然读出；禁主观跳步；分歧两方并录＋判据优先级序机械合并

## 〇 第零步申报

- skillsLoaded: `cw-heavy-piece-joint`（v1.0，20261209 铸）＋ `cw-ci-sop`（v2.17，20261212 现役增量）
- cardsRead: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（全文 56 行；本卷引用其 zb22 MISMATCH 判例、round3 语料库收队行、rwf v0.1/v0.2 收队行）
- named paths read: `D:/ComplexAnalysis/rocqwash/engine/rwf_spec.py`（docstring 契约 :3-171＋常量 :184-215）＋ `D:/ComplexAnalysis/rocqwash/engine/rwf_run.py`（八段 :13-41＋journal/feedback 契约 :43-104）
- 裁决依据源: 本 ask 给定的判据名与 zb22 点名＋下面「实测锚」节的当场实跑输出

## 一 实测锚（全部为判定席当场实跑·非转抄）

**锚 A·首轮命令（ask 点名的 exact 命令，原样执行）**

命令:
```
python -I -c 'import json;d=json.load(open(r"D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/index.json",encoding="utf-8"));from collections import Counter;print(Counter(x.get("category") for x in d.get("documents",[])));print("routes=",len(d.get("mcp_routing",[])))'
```
输出:
```
Counter({'card': 112, 'process': 59, 'terminology': 35, 'doc': 31, 'routing': 14, 'skill': 13, 'constraint': 8})
routes= 14
```
读数: documents 合计 112+59+35+31+14+13+8 = **272 原子**；`mcp_routing` = **14 条路由**。ask 括注写「272 atoms/8 routes」——272 与实测咬合；「8」对上的是 atom_sources 里 `routing.jsonl` 的 lines=8（见锚 C），现役路由原子实为 14。两数并录，以实测为准。

**锚 B·index 顶结构（python -I 实读 index.json）**

- 顶键: `atom_lines_total / atom_sources / built_at / categories / category_counts / dedupe_dropped / dedupe_key / documents / mcp_routing / root / schema / total_docs / vault`
- `total_docs=272`，`schema=cw.techdoc-vault-index/2.1`，`atom_lines_total=272`，`category_counts` 与锚 A 的 Counter 逐项一致
- document 原子键: `id / category / rel_path / abs_path / source_path / title / keywords / symptoms / mcp_tools / skills / summary / md5`（sample 实录: `r3-skill-coq-toy-replacement`，source_path 带 `SKILL.md:3,14-23` 行号锚）
- mcp_routing 原子键: `scenario / symptoms / skills / mcp_tools / guidance`

**锚 C·路由原子 14 条的全名与出身（python -I 实跑逐条打印）**

14 条 scenario: 外派包铸造 / 验收判定卷铸造 / 施工票工单铸造 / 门B债清偿波 / 工单修复波 / 交接卷铸造 / CI 症状→ci_triage 族 / 编译慢红→abl1_4b_compile 族 / 修复阻塞→cw-heavy-piece-joint N0-N8 / 重件拆分 Z 绕行 / 回执交付验收→PRM 五点链 / 外派→cw-wf-dispatch 七步 / 语域清洗→free 族 / 机算转录→free-transcribe。

出身分账（source_path 实测归类）: **8 条来自 round1-2-discussion**（与 atom_sources `routing.jsonl lines=8` 对上——ask 括注「8 routes」即此源行数）＋ **6 条各锚一份具名文书**（工作流脚本正典 20261206 / R1-θψ文献查证闸判定 / R1-R2施工票工单 / mu-gap-verdict-20261210 / RH-工单修复波 dwf.ts / 交接-20261114）。

路由原子引用的动作词表（机械计数）: **11 个去重 skill ＋ 13 个去重 mcp_tool**。这 24 个名字就是 T1 纯查表可达的**全部动作词表**——超出即 GAP。

**锚 D·引擎契约面（Read 实读）**

- `rwf_spec.py:10-115`: rwf-wave/1 严格形——六顶键（wave/shared/phases/plugins/prm/holes）**缺键与未知键皆红**；每条红以 dotted-path 点名病灶字段；R1-R6 六规则（seat 重名/ask_template 易变值/gate 必 argv 数组/join 枚举/plugin 入口/holes 形）；易变值屏（timestamp/run-id/counter 三族，:109-121）；journal append-only＋replay 判词必须等于 settled 判词（PH-C9-REPLAY-DIVERGE，:150-158）；退出码 0/1/2（:160-170）
- `rwf_spec.py:190-215`: 六顶键＋五 plugin 槽位（before_intake / after_route / ask_transform / receipt_adjudicator / feedback_sink）常量表
- `rwf_run.py:13-41`: 八段——intake/journal/resume/gates/seats/prm close/receipt/hooks；seats 的 ask_template **只渲染 path/id 槽（paths-not-contents）**；gates 走 argv 子进程、stdout/stderr 双捕、`expect_rc` 非零也是值不是失败
- `rwf_run.py:43-75`: journal 五键契约（append-only·零易变值·resume=replay）；PRM 反馈契约（每次 PRM/MCP 调用落一行九字段 PRM-FEEDBACK v1.0）
- `rwf_run.py:99-103`: dry-run＝PLAN 正形——全计划全哈希、零执行零 journal 行
- `engine/plugins/task_intake.py` docstring: 「zero-LLM assembly……every output is a deterministic function of (task_card bytes, index bytes, ledger bytes)」——before_intake 槽查表腿已在役（registry.json 实读: before_intake=["task_intake.py"], receipt_adjudicator=["prm_close.py"], ask_transform=[] 空）
- `engine/plugins/registry.json` 实读全文: `{"kind": "rwf-plugins/1", "slots": {"before_intake": ["task_intake.py"], "after_route": [], "ask_transform": [], "receipt_adjudicator": ["prm_close.py"], "feedback_sink": []}}`

**锚 E·判例卡锚（mu-gap-verdict-20261210.md）**

- :44 zb22 MISMATCH 判例: 「ZB22-doorb-debt（1847 件 115M）u16 判 **MISMATCH/G2/HIGH·escalate·debt_clear=false**——W0 组包虚报 wound_closed=true 被证据抵触·判席零容忍拒 MATCH＝防线实弹」——**无界声明风险的第一手代价**: 一个凭叙事自报 closed 的包被打回，1847 件/115M 全额返工
- :50 round3 语料库收队: 272 原子八源铸成、Phase-1 数据层成；**生长原料在册**（exp-ledger 838 行未逐行铸、回执族 150+ 件）
- :52 rwf v0.1 收队（引擎落成·selftest 12/12）；:54 rwf v0.2 触发层（形式化推导三席＋机械和解裁决卷「判据优先级序·禁人裁」＝本卷格式的前例）

## 二 判据表（先铸·每判据带依据锚）

| # | 判据 | 判据内容（可机械读出的问句） | 依据锚 |
|---|------|------------------------------|--------|
| C1 | **C-coverage** | 查表面能否覆盖现役请求类？覆盖面＝14 条路由原子的 scenario∪symptoms 词表＋24 个动作名（锚 C）；表外类是否现实存在？ | 锚 A（实测 272/14）＋锚 C（14 条全名＋6+8 出身分账） |
| C2 | **C-determinism** | 计划是否可 schema 验证＋判据可引？零跳步律要求计划形可机检、每步可溯到原子（atoms 自带 source_path 行号锚，锚 B） | rwf_spec.py:10-115（严格形＋六规则）＋宪法「形式化推导纪律」（本 ask 顶部·用户令 20261212 再申） |
| C3 | **C-error-economics** | 错计划的爆炸半径 vs GAP 拒收的延误成本，哪个有界？ | 锚 E :44（zb22: 无界声明＝1847 件 115M 返工）＋cw-heavy-piece-joint §4.8（缺报/缺闸＝废单机械拒收重派·延误单位＝一席一轮） |
| C4 | **C-growth** | 该档位能否让 index 生长？纯查表的输出空间＝现役原子空间（锚 C 词表），新类只能靠人手补原子 | 锚 B（atom_sources 固定八源）＋锚 E :50（生长原料已在册等待入链的机制）＋ask 给定的架构要求（T2 沉淀＝「the growth loop the architecture requires」） |
| C5 | **C-economy** | 规划席成本 vs 人手铸计划成本；触发频度是否有界？ | task_intake.py docstring（查表零 LLM·已在役）＋rwf_run.py:24-29（seats 走 carrier·ask 模板只渲 path/id） |

**判据优先级序（声明·机械合并规则）**: C2（宪法级·零跳步）> C1+C4（合判 T1/T2）> C3+C5（验证者与平局裁定）。执行序: 先用 C2 杀掉不合格候选，再在幸存者之间按 C1+C4 定档，最后用 C3+C5 复核无矛盾。与 mu-gap 卡 :54 的机械和解卷同一格式（判据优先级序·禁人裁）。

## 三 逐候选评估

### T1 纯查表（plan fully from index routing atoms; uncovered → GAP-refused）

| 判据 | 读出 | 依据 |
|------|------|------|
| C1 | **不合格**: 词表封死在 14 scenario＋24 动作名（锚 C）；「表外类现实存在」已实测成立——本 ask 自己的类（波计划生成档位推导）就不在 14 条 scenario 内； coordination 系统自身的建制波（语料重建、引擎升级、档位推导）均无路由原子 | 锚 A/C |
| C2 | **合格**: 查表输出是 index 字节的确定性函数（task_intake docstring 同律）；每步可引原子 id＋source_path | 锚 D |
| C3 | **一好一坏**: 错计划风险≈0（只会照抄已验证原子），但 GAP 拒收的延误无界——每类新波都要人手先铸路由原子才放行；mu-gap 卡 :50 实录 GAP-[ROUND3] 三条「讨论裁决无盘面正本」积压待落盘票——GAP 积压是现实发生的形态 | 锚 E :50 |
| C4 | **不合格（结构性）**: 输出空间＝输入空间，index 永不生长；新原子只能来自人手，生长原料（:50 在册）无机制通道可入链。**架构要求的生长环在 T1 下不存在** | 锚 B/E |
| C5 | 边际成本零，但被 C3 的延误成本反噬（每个新类＝一次人手全程铸造） | 锚 D |

小结: 确定性满分、覆盖与生长双缺。**T1 是 T2 的退化特例**（见 T2 细则第 5 条——T2 的规划红分支就落回 T1 行为），不是独立可行档位。

### T2 查表先行＋受限规划席＋沉淀（lookup-first + constrained-planner + sedimentation）

| 判据 | 读出 | 依据 |
|------|------|------|
| C1 | **合格**: 覆盖面＝查表面（14 类）∪ 规划席可达类（有界开放）；未覆盖类不再拒收而是进入规划通道 | 锚 A/C＋细则 §四 |
| C2 | **合格（受限是本档位的定义）**: 规划席产物**必须**是 rwf-wave/1 JSON 并过 rwf_spec.py 严格形（缺/未知键皆红·易变值屏·gate 必 argv）；判据可引由机械 gate 执行（每个 phase 引用 ≥1 个在册原子 id，id 存在性由 gate 脚本对 index.json 计数） | rwf_spec.py:10-115＋细则 §四.1 |
| C3 | **有界**: 错计划的最坏半径＝一轮 wave（gates 以 expect_rc 机械判读·journal 留痕·resume 只重放 settled 行）＋首轮自验证 gate（计划先验证自己）把 schema 病在零执行成本处拦截；沉淀闸把「一次成功」与「永久生效」分离（失败原子的晋升被机械阻断）。GAP 延误只在规划席也红时发生，且那正是应该人审的点 | rwf_run.py:19-29, 43-65＋锚 E :44 的教训（无界声明必须被 schema+判据双重封死） |
| C4 | **合格（本档位的立档理由）**: 沉淀即生长环——计划在 GAP-[PLAN]-[n] 登记下跑一次，成功后机械铸新路由原子入 index；index 从固定八源变为「八源＋沉淀流」，生长原料有了机制通道 | 锚 B/E＋细则 §四.2 |
| C5 | **有界**: 规划席只在查表 miss 时触发（频度可由 journal 的 GAP 行机械计数）；每次成功把该类的未来成本永久归零（晋升后查表即中），成本随覆盖增长单调下降 | task_intake docstring＋细则 §四.2 |

小结: 五判据全过，且 C3/C5 的界都落在已有机械件（rwf_spec/journal/gates）上，无新信任面。

### T3 自由 LLM 规划（no schema bound）

| 判据 | 读出 | 依据 |
|------|------|------|
| C2 | **直接淘汰**: 无 schema 绑定 ⇒ 计划形不可机检 ⇒ 判据不可引 ⇒ 零跳步律与 ask 自带宪法（计划必须 schema 验证＋判据可引）双重违反。此判据是宪法级，单独一票否决，不再看其余判据 | 宪法「形式化推导纪律」＋C2 优先级 P1 |
| C3 | 附带不合格: zb22 判例已实测「凭叙事自报 closed」的代价＝1847 件 115M 返工；T3 把这个风险从包级放大到计划级（错计划派出的每一席都在爆炸半径内） | 锚 E :44 |
| C1/C4/C5 | 覆盖与生长名义最大，但因 C2 一票否决不进入比较（机械合并规则: 优先级序上被杀的候选不参与下游判据） | 本卷 §二 |

## 四 档位结论＋决策规则

**决策规则（优先级序执行）**:
1. **P1·C2 一票**: T3 无 schema 绑定，违零跳步律 ⇒ 淘汰。
2. **P2·C1+C4 合判**: T1 实测覆盖 14 类且有类外请求实证（本 ask 即表外类），生长环结构性缺失 ⇒ 淘汰为独立档位（保留为其退化特例）。
3. **P3·C3+C5 复核**: T2 的错误半径与成本界都由既有机械件承载（rwf_spec 严格形/journal/gates/dry-run），与 zb22 教训的封堵方向一致，无矛盾 ⇒ 通过。

**结论: 取 T2（查表先行＋受限规划席＋沉淀）**。这是 C1-C5 在声明过的优先级序下的唯一自然读出，非偏好选择。

**T2 施行细则**:

1. **查表腿（现役件·零新建）**: `task_intake.py`（before_intake 槽，registry 已注册）继续做症状/关键词×272 原子的机械匹配；命中 ⇒ 直接由路由原子的 guidance/skills/mcp_tools 装配计划（零 LLM，输出仍是 index 字节的确定性函数）。
2. **miss ⇒ GAP-[PLAN]-[n] 登记**: 查表未命中时机械落一行 GAP 登记（n 取现役最大序号＋1，重号 fail-loud）——登记即人审点位 HP1（见下）。登记后开规划通道，不静默拒收。
3. **规划席产物 schema（双件束）**:
   - `plan.json`: kind rwf-wave/1，**必须过 `rwf_spec.py` 现役验证面**（严格六顶键；seat 唯名；ask_template 零易变值；gate 必 argv＋expect_rc；holes 五键内形）。计划的 provenance 不新增键（rwf_spec 未知键即红），落在既有槽: 波的 `shared` 指向判据卷、hole 条目登记槽名。
   - `derivation-plan-<plan-id>.md`: 判据表＋逐 phase 判据引用卷（本卷同构），放 derivations/（与本卷同写域）。
   - **判据可引的机械化**: 首个 gate＝`python -I rwf_spec.py --spec plan.json`（expect_rc=0）；第二个 gate＝原子引用检查器（argv 小脚本，纯 stdlib·后铸）: 逐 phase 校验其判据引用列里每个原子 id 确在 index.json documents[].id，计数不足即红。两 gate 全 argv 数组形，落 plan.json 的第一 phase，**计划在零执行成本处先验证自己**。
4. **规划席本身是普通 seat**: 经 carrier 面（rwf_run 第五段）派发，ask_template 只含 path/id 槽（paths-not-contents，rwf_run.py:24-29）——无任何特权通道；其 ask 由查表 miss 触发的派发方装配。
5. **规划红 ⇒ 落回 T1 行为**: schema 红或原子引用红 ⇒ GAP-[PLAN]-[n] 行记红收场，请求按 T1 口径拒收（人工铸路由原子后重派）。T2 在失败分支严格不弱于 T1。
6. **沉淀触发（auto-promote）**: wave 收口且 `expect_rc` 全中＋receipt_adjudicator（prm_close，现役）接受 ⇒ feedback_sink 槽（registry 现空——沉淀铸字员是其天然首任）机械铸一行新路由原子（scenario/symptoms/skills/mcp_tools/guidance 六键，guidance 引计划回执与 plan.json 路径），追加到沉淀流 `routing-sediment.jsonl`（语料库 atoms 目录旁，与既有八源并立、不动八源一字）。**沉淀闸＝一次成功晋升一次**；失败计划的原子铸造被机械阻断（无回执即无原料）。
7. **查表面即刻吃到生长**: 查表腿的匹配域＝served index ∪ 沉淀流（task_intake 增一个 fragment 读取面，机械小改）——晋升即生效，不等人审。canonical index 的重建仍走既有仪式（round3 语料库收队时的双形索引＋审计八项＋md5 抽验，mu-gap 卡 :50）——重建时把沉淀流并入 canonical，重建前沉淀行带 `status:"sediment"` 标。
8. **人审点位（两处·其余全自动）**:
   - **HP1·GAP 登记时点**: miss 类请求第一次出现的登记行是唯一的人可见拦截面——人可在此直接供给现成原子（若有）把该类收回查表面，取消规划席派发。
   - **HP2·canonical 重建时点**: 沉淀流并入 canonical index 的重建审计（既有八项＋md5 链）是人审第二点——错误晋升在这里被逐出（沉淀行撤销·GAP 行重开）。判例依据: v0.2 触发层「不碰在飞 registry.json」的两层制（mu-gap 卡 :54）——生长要快（fragment 即刻生效），正典要稳（重建审计把关）。
9. **记账与回流**: 每次规划触发/沉淀/重建各落 journal 行（append-only·resume 可重放）；PRM 反馈律照 rwf_run.py:67-75 的九字段契约执行。

## 五 分歧并录（无·记录合并过程）

三候选在优先级序下无存活分歧: T3 死于 P1（C2 宪法级一票），T1 死于 P2（C1 覆盖实测＋C4 生长结构性双杀），T2 为 P1/P2 幸存者且 P3 复核无矛盾。无两方可录的分歧点，无需合并仲裁。

## 六 PRM/MCP 反馈行（PRM 反馈律·随执行卷回流）

本波判定席调用 PRM/MCP 面次数＝**0**（rocqwash MCP 面在本会话中断连，判定席亦无需要其服务的步骤；全部判定基于本地 Read 与 python -I 实跑）。按契约如实记零行，不虚记。

## 七 本卷未运行项（诚实边界）

- 细则 §四.3 的原子引用检查器为「后铸」件，本卷未写未跑——其规格（stdlib/argv/对 index 计数）为本卷裁定，实现归后波。
- 沉淀流 fragment 读取面（§四.7 的 task_intake 小改）未实现未测。
- 未跑 rwf_spec.py/rwf_run.py 的 selftest（本波不改这两个文件；其现役状态引用 mu-gap 卡 :52 的 selftest 12/12 收队账，标注为转抄非本波实测）。

## 八 来源清单

- 实跑: 锚 A（ask 点名命令·原样）＋锚 B/C（python -I 三连，读 index.json）
- Read: rwf_spec.py（:1-229）· rwf_run.py（:1-120）· task_intake.py（:1-60）· registry.json（全文）· mu-gap-verdict-20261210.md（全文 56 行）
- Skill: cw-heavy-piece-joint（全文）· cw-ci-sop（全文，载入面）
- ask 自带材料: 判据名五件（C-coverage/C-determinism/C-error-economics/C-growth/C-economy）· T1/T2/T3 候选定义 · zb22 MISMATCH 点名 · 输出路径与写域

——判毕 20261212·档位=T2·判据优先级序 C2>C1+C4>C3+C5 机械合并·零人裁
