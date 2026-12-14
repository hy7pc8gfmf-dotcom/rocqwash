# route-ci-extension-v1 (20261213)

route 面 CI 域扩展规格（SPEC-ONLY）。owner: 实现席11·route 面 CI 域扩展。
status: 规格轮产物·本轮零代码·零注册·仓内唯一落地物=本文件（PRM 回灌包落 attn/_prm 仓外工作面）。20261213 增补：§3.5 T 族 toy-proof 症候路由行候选三行（白皮书 TG3/TG4/TG7 分级审计处方）。
效力: 现役 route-table-v2.md 与 tools/mcp_server.py 一字不动；本文件只对未来轮的追加行为与注册通道出正形。
知识源: D:/CI/cards 三卡＋cw-ci-sop v2.18＋D:/CI/CI_Set.md＋白皮书-证明体分级审计与玩具级防线-v1.0-20261213（只读引用·§6 SOURCES）。

## 0. 裁决摘要

1. 本文件是规格不是改刀面：不追加 route-table-v2.md、不动 roster、不注册 skill_query。
2. CI 域路由族=附加候选集：16 病型症候路由行（§3）只给出正形，投运须过 §4 refreeze 协议五步。
3. 路由目标文法=ci-knowledge.json id×crosswalk 桥（face@锚）；S01/S07 已于 20261213 落盘（§1.7），候选集 id 已对咬落盘正表 CI-K-P01-P16（§3.1）。
4. 注册裁决：本轮不注册；roster 冻结 78（tools/mcp_server.py:288 实证）；注册步骤沿 docs/skillmcp-derivations/decision.json 谱系后续轮（§5）。
5. toy-proof 症候路由行=T 族候选集追加（§3.5·20261213 增补）：「Proof body 仅 reflexivity」/「仅 lia」/「GRADE 缺失」三行路由到白皮书分级审计处方 TG3/TG4/TG7；不占 CI-K id（ci-knowledge.json pathology 16 条无 toy-proof 条目·造 id 即违 §5.4 律），投运沿 §4 同协议整块进出。
6. ext 源症候路由行=E 族候选集追加（§3.6·20261214 增补）：按融合后正典 ci-knowledge.json 新增 56 条外部权威锚（pathology P17-P23 / precedents J06-J15+W11-W27 / taboos T25-T28 / calibration_canon C07-C24），以 16 条主题代表行（E01-E16）全谱覆盖 56/56 条目（含 Salikhov Poincaré 根限/Niven 四槽/Bugeaud 三族与 Bailey 2012 边界锚/Banach 非交换尾界/map-nth 单步判决/Stoneham 移位恒等及余 10 族）；目标直用 §2.1 正形 `<CI-K id> x <BUILD|CERT>@<0914145|49064485420>`，全表 13+16+3+16=48<=64，frozen head S1-S13 与既有一切候选行一字不动，投运沿 §4 同协议整块进出。

## 1. 现役面事实基线（as-is·本会话实读锚）

### 1.1 头部与状态行（route-table-v2.md 逐字）

- L1: `# route-table-v2 (20261212)`
- L3: `skill_query NOT registered yet (roster=78, tools/mcp_server.py:288; reg steps in docs/skillmcp-derivations/decision.json). manifest md5 mismatch = stale = never served.`
- L4: `Call: skill_query(skill_id?|null=family-wide,mode? symptom-search|section-fetch|list|batch,query?,queries?<=8);unknown=SKILL-ID-UNKNOWN;zero-hit=NOT_FOUND;over-cap=CAP-EXCEEDED(8q*8hits*8lines=64).`
- L6: `## routes (top symptom route per skill; symptoms verbatim from manifests' symptoms fields; anchors=query_examples; fetch=manifest sections[].lines -> SKILL.md L-range)`

### 1.2 现役 13 条 skill 症候路由行（route-table-v2.md L8-20 逐字·冻结保护块）

```
1 coq-toy-replacement: 玩具证明要换成非平凡证明 -> s01
2 cw-ci-sop: 编译绿但提取爆·runner 掉线 -> s09 s02
3 cw-crossline-assets: 跨线资产区在哪 -> s01
4 cw-deep-mining: 旧难度判定还作数吗 -> s01
5 cw-dispatch-protocol: 任务书模板在哪复制 -> s30
6 cw-heavy-piece-joint: 这个 .v 要不要拆·首编太慢撞帽 -> s03 s05
7 cw-leafification: 文件太大要不要拆·拆完一叶还是红 -> s01 s02
8 cw-paper-sop: 论文语句能不能自己改写 -> s02
9 cw-recursive-sop: 跑完一票不停 -> s01
10 cw-tail-supply: vm_compute 编译爆炸 -> s06
11 cw-wf-dispatch: 外发包有哪几件 -> s01
12 rocqwash-mcp-calling: 要调 rocqwash 工具面从哪开始 -> s01
13 rocqwash-net-ops: git ls-remote failing·API 000·hosts 死钉 -> s01 s02
```

### 1.3 frozen head（route-table-v2.md L26-28 逐字）

`S1-S13: docs/skillmcp-derivations/ADJUDICATION-skillmcp.md L125-166 + behavioral_lines[] per manifest. Read before acting.`

冻结纪律语义：frozen head 是行为第零读（Read before acting）；任何追加轮不得改写其指向与内容。

### 1.4 roster 面（mcp_server.py 实读）

- tools/mcp_server.py:288 `SELFTEST_ROSTER_COUNT = 78`；L287 注明 `a roster change re-freezes this value and EXPECTED_TOOLS in tests/t_mcp_face.py in the same round`。
- tools/mcp_server.py:5641-5643 selftest 断言 `len(TOOL_SPECS) == SELFTEST_ROSTER_COUNT`：任何 roster +1 不同步全改点清单即在 selftest 面爆红（fail-loud）。

### 1.5 注册谱系闸态（decision.json 实读）

- registration.conflict_gate_steps 五步（decision.json:130-137）：count_guard R3 八方相等 → git 并发闸 → +1 改点清单（roster 78→79 全点位）→ post-edit count_guard 79 → pilot 四件 battery。
- gate_state_at_merge（decision.json:138-142）：count_guard `6/6 PASS at roster 78`；git_gate `FIRED`（README.md / README.zh.md / docs/mcp.md / docs/CAPABILITY-INDEX.md / cw.sh / README-cw.md dirty in-flight）→ `registration deferred maintained`。

### 1.6 cap 面（decision.json）

- caps（decision.json:103-108）：route_table_tokens=640（always-on 8 行×80 token）、query_result_lines=64、batch_size=8；`caps compose by multiplication never clamp`。
- surface 分离裁决（decision.json:88）：list 面（全库路由表 13 行）受 query_result cap（13<=64）约束，不触 640-token always-on 路由面（DIV-4 surface separation）。

### 1.7 CI 知识面与桥面（S01/S07 落盘实勘·20261213）

- docs/ci-knowledge/ci-knowledge.json（schema rocqwash-ci-knowledge/1）：counts= pathology 16 / precedents 15 / taboos 5 / calibration_canon 6 / total 42；vocab.gates 冻结 11 值：DEP-PRECHECK / BUILD / S1 / gate1 / gate2 / gate3 / gate4 / gate5 / gate6 / gate7 / CERT；gates_unfilled 注记含 gate3/gate5。
- docs/ci-gate-crosswalk.json（schema rocqwash-ci-gate-crosswalk/1）：gates 七行（gate1-7·各带脚本权威路径/语义/knowledge_ids）＋workflow_prechecks annex（S4 行·显式收口 DEP-PRECHECK 系工作流 step 非 gate）；gate3 行 knowledge_ids=[]（未铸待补）；gate5 行 knowledge_ids=[P14,W02]（vo 检疫域已铸）；gate4 行 knowledge_ids=[T20,P13,W03]。
- tools/prm_ci_knowledge.py 已落盘（S05 查询面）——其 roster 状态归 §5 裁决管，本规格不改。

## 2. CI 域路由族正形（to-be）

### 2.1 目标文法

- CI 行目标=双元组：`<CI-K id> x <bridge>`；读作「知识条目 × 桥锚」。
- CI-K id：`CI-K-[PJWTC]-NN`（ci-knowledge.json schema id_rule `^CI-K-[PJWTC]-[0-9]{2}$`）；本候选集全部落 P 族（病型面）·见 3.1。
- bridge：`<gate-face>@<anchor>`；gate-face 必须取自 ci-knowledge.json vocab.gates 冻结词表（§1.7·11 值）**且等于所路由条目的 gate 字段值**（行→条目同面咬合）；anchor=一手锚（炉号/提交短号/判例链号），须落在该条目 anchors.furnace_runs∪commits 集内；族级缺锚行（条目 furnace/commit 双空）用判例链号 fixchain12-20（QEQ 卡 L31 实证清单）。
- 双闸解析：gate1-7 形 face 在 crosswalk gates[] 七行有对应桥面行；BUILD / DEP-PRECHECK / CERT / S1 系非 gate 形，过 vocab.gates 词表闸＋workflow_prechecks annex 收口（crosswalk 明注 DEP-PRECHECK 系工作流 step 非 gate）。
- 机械可分性：现役目标 token 形如 `sNN`（段 id）；CI 目标以 `CI-K-` 前缀起头并带 ` x ` 连桥符，解析面零碰撞（前缀判别即分流，无前缀=旧文法原样走）。

### 2.2 行文法

`C<NN> <症候短语> -> <CI-K id> x <bridge>`；行键 C 前缀两位零填充，与现役数字行键（1-13）互斥。

### 2.3 additive-only 四律

1. 现役 13 条路由行（1.2 块）一字不动：追加轮 diff 在 L8-20 区域零 hunk。
2. 头部 L1-L6、`## batch`（L22-24）、`## frozen head`（L26-28）三区一字不动；L3 状态行 `NOT registered yet` 在 CI 行投运轮保持逐字（改写权只在真注册轮的注册席）。
3. CI 行只许以新子节 `### ci-domain (additive)` 追加在 `## routes` 节末；禁插行、禁重排、禁改现役行号。
4. 每轮追加整块进出（16 行全进或全不进）；禁子集残留（半冻结态）。

### 2.4 cap 账

- 追加后 routes 全表 13+16=29 行，落 list 面管帽：29<=64（query_result cap·decision.json:88 surface 分离裁决）；不触 always-on 640-token 路由面（那是 8 行 routing.jsonl 面·decision.json:44-48）。
- 单行预算<=80 token（decision.json:46 max_tokens_per_row）；计径承 DIV-2 双率律（decision.json:126·token 数字须带语料与声明率·bytes 是唯一测量）：本规格按 ~3 B/token CJK-dense 声明率折算单行硬界 240 bytes，验证器按 bytes 断言（§7 检查 4）。

## 3. 16 病型症候路由行候选集

源=E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211 卡：L16-29 病型对照表 14 行＋L42-43 wave-2 判例 3/4 两行＝16 病型。

### 3.1 id 对映（已咬合落盘正表·不再属提案）

- S01 id 派生律（crosswalk id_derivation_rules 承引）：`P* = E-CI-QEQ 卡「病型→修法对照」表行号（P13=L28·P14=L29）`——P01-P16 与卡 L16-L29（14 行）＋L42＋L43（2 行）一一对映。
- 落盘实勘（本会话 python 读 ci-knowledge.json pathology）：16 条目 anchors.line 恰为 16,17,…,29,42,43，与 §3.4 源覆盖账逐行相等；每条目 gate/phase/锚全账见 §3.4。
- 行键 C01-C16 是路由行键（route-table 侧），CI-K-P01-P16 是知识条目 id（ci-knowledge.json 侧）；对映关系 N=N 机械恒等，无自由度。

### 3.2 桥面词表（ci-knowledge.json vocab.gates 冻结 11 值·本规格不自设词表）

| face | knowledge 侧 | crosswalk 侧 | 本轮候选行 |
|---|---|---|---|
| BUILD | 词表在册·编译环语句债面（洋葱剥离循环·PH02/PH03 主面） | 非 gate 形·无 gate 行（过词表闸） | 14 行（C01-C12·C14·C16） |
| DEP-PRECHECK | 词表在册·闭包预检工作流面（PH01） | 非 gate 身份·workflow_prechecks annex 显式收口 | 1 行（C15） |
| gate4 | 词表在册 | gates 行已铸（knowledge_ids=[T20,P13,W03]） | 1 行（C13） |
| gate1 / gate2 / gate6 / gate7 / CERT / S1 | 词表在册（预留） | gate1/2/6/7 行已铸各带 knowledge_ids | 0 行（预留） |
| gate5 | 词表在册·gates_unfilled 注记含之（条目侧无 gate5 标） | gates 行已铸（vo 检疫域·knowledge_ids=[P14,W02]） | 0 行（P14 条目 gate=BUILD·桥随条目面走 BUILD） |
| gate3 | 词表在册·gates_unfilled 注记含之 | gates 行 knowledge_ids=[]（未铸待补） | 0 行·禁造桥 |

双注记如实分立：S01 侧 gates_unfilled=[gate3,gate5]（无条目打 gate5 标·蓝图为「未铸待补·不许编造」）；S07 侧 gate5 行已铸 [P14,W02]（域级桥）——条目标与域行两说并存不矛盾；C14 桥面随条目 gate=BUILD 走，不取 gate5。gate3/gate5 无专域判例的缺席实证仍以三卡 grep 0/0/0＋§6·H（SKILL.md L436-455）通读零命中在卷（SOP 其余节 gate3 跨树/gate5 注记属 ABL/staging 线·SKILL.md L218/L245/L254/L298）。

### 3.3 候选块（投运正形·逐字16行）

```
C01 rewrite 咬 Qeq 引理·报 Found no subterm matching -> CI-K-P01 x BUILD@fixchain12-20
C02 rewrite 多元逗号序逐个炸 -> CI-K-P02 x BUILD@fixchain12-20
C03 括号内句点序列 by (tac1. tac2). 语法非法 -> CI-K-P03 x BUILD@fixchain12-20
C04 N/Q 作用域叠加·Q 比较缺 %Q 标注 -> CI-K-P04 x BUILD@fixchain12-20
C05 参数名遮蔽 BinNums.N 模块 -> CI-K-P05 x BUILD@fixchain12-20
C06 Qmake positive 型位传 Z.pos -> CI-K-P06 x BUILD@fixchain12-20
C07 inject_Z 传 N 项或 Z.of_N 套 Z 项 -> CI-K-P07 x BUILD@fixchain12-20
C08 Record 末字段缺 } -> CI-K-P08 x BUILD@fixchain12-20
C09 mkXxx 构造子缺 Record 参数位 -> CI-K-P09 x BUILD@fixchain12-20
C10 lia 偶发 Cannot find witness·前后轮漂移 -> CI-K-P10 x BUILD@fixchain12-20
C11 QleS 载体上 setoid_rewrite 报 UNDEFINED EVARS -> CI-K-P11 x BUILD@5e985ab
C12 Z 层目标 * 1 与既有 Zle 引理不同型 -> CI-K-P12 x BUILD@fixchain12-20
C13 gate4 词面含 ISO 破折日期戳（`2026-12-13` 形） -> CI-K-P13 x gate4@49063764278
C14 跨代 .vo 报 makes inconsistent assumptions -> CI-K-P14 x BUILD@6842d85
C15 移植件缺 star_disc·上游本体缺席 live-red -> CI-K-P15 x DEP-PRECHECK@49058908719
C16 Qle 收口 QleS 载体·unfold Qle 9.3 不展开 -> CI-K-P16 x BUILD@5e985ab
```

### 3.4 源覆盖账（16 行×卡行）

| 行 | 症候要点 | 桥 face | 修法知识体要点（S01 条目内容指针） | 源锚（QEQ 卡） |
|---|---|---|---|---|
| C01 | plain rewrite 咬 Qeq 引理 | BUILD | setoid_rewrite 走集合体；或 unfold Qle, inject_Z 后纯 Z 层 lia/exact | L16 |
| C02 | rewrite 多元逗号序逐个炸 | BUILD | 每个改独立 setoid_rewrite 句 | L17 |
| C03 | 括号内句点序列语法非法 | BUILD | 改分号序或花括号块 | L18 |
| C04 | N/Q 作用域叠加 | BUILD | Q 比较必须 (0 < ...)%Q 作用域标注 | L19 |
| C05 | 参数名遮蔽 BinNums.N | BUILD | forall 类型位写 BinNums.N；字段/体类位参数照用 | L20 |
| C06 | Qmake 型位传错 | BUILD | 勿传 Z.pos q（Z 型）进 positive 位 | L21 |
| C07 | inject_Z 型位传错 | BUILD | 勿传 N 项；勿 Z.of_N 套 Z 项 | L22 |
| C08 | Record 末字段缺 } | BUILD | 对齐 C0_SetOrderQ 样板：末字段无句号，以 `}` 收口 | L23 |
| C09 | mkXxx 构造子缺参 | BUILD | 补全参数位（b x W j m N K w + 全字段） | L24 |
| C10 | lia 上下文敏感偶发 | BUILD | 重试或显式 N.le_trans 链替代 | L25 |
| C11 | QleS 载体 setoid 屏障 | BUILD | 先展开 Qle 走纯 Qle 层；收口用 goal_QleS_from 或内联 destruct Qle_bool + Qle_bool_iff + discriminate | L26 |
| C12 | Z 层 * 1 不同型 | BUILD | rewrite Z.mul_1_r 归一后 exact | L27 |
| C13 | ISO 破折日期戳 | gate4 | 改八位规范形 20261213；肃清后落岸（炉 49063764278 FAIL→0914145 全绿） | L28 |
| C14 | 异代 .vo inconsistent assumptions | BUILD | 弃用供给 .vo，从 .v 源对本树重编即解（判例②·DEPPRECHECK 卡 L45 正形三） | L29 |
| C15 | 移植件缺上游本体 | DEP-PRECHECK | verbatim 摘块整段搬运勿手抄转写；漏项靠迭代编译揪出（判例③·炉 49058908719→5e985ab） | L42 |
| C16 | Qle_QleS iff 桥 | BUILD | 命名引理 Qle_QleS + destruct (Qle_bool x y) eqn:Eqb + proj2 (Qle_bool_iff x y) + discriminate（判例④·5e985ab 正典） | L43 |

覆盖断言：源锚恰为 L16-L29（14 行）＋L42＋L43（2 行）＝16，与卡「16 病型」全谱零缺零重；且与 ci-knowledge.json pathology 16 条目 anchors.line（16..29·42·43）逐行相等（验证器 check6 双面读证）。

### 3.5 toy-proof 症候路由行候选追加（TG 面·additive-only·20261213 增补）

源=D:/ComplexAnalysis/attn/跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md（派发方受理席铸·ZB31 役触发·一手锚 48 Thm·246 Def·基线 head 0914145 run 49064485420）。三症候各路由到白皮书分级审计处方（TG 闸·处方账见下表），不入 CI-K-P 族——ci-knowledge.json pathology 16 条无 toy-proof 条目，造 id 即违 §5.4「不在候选集外私造行」律。

T 族文法（行式承 §2.2·目标面变体在此训明）：

- 行键 T 前缀两位零填充（T01-T03），与现役数字行键（1-13）及 C 族行键（C01-C16）机械互斥。
- 目标 token 以「白皮书TG」起头带 ` x ` 连桥符：与 sNN（段 id）、CI-K-（知识 id）前缀判别零碰撞（§2.1 同律推广）。闸编号一律 TG1-TG7（白皮书波内预演闸·禁与 CI gate1-7 真闸混写）；「白皮书TG」face 不入 ci-knowledge vocab.gates 词表（那是 CI 真闸词表），T 族桥面合法性由白皮书 §三/§六承担。
- bridge anchor=ZB31 役一手锚（白皮书 §九·ZB31 v2 工作流七闸＋C/M/T 分级内嵌）。MCP 工具承白皮书 §六候选：TG3/TG4 检测=toy_proof_scan（TOY_STRONG/TOY_LIGHT·承继 coq-toy-replacement 方法论）；TG7 核验=proof_grade_audit（GRADE 注释对照 tactic 表）。
- 旁证锚：QEQ 卡（E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md）20261213 wave-3 增补已将同三症候处方铸入其病型→修法对照表第 15 行（卡 L31：GRADE 标注缺失/reflexivity 玩具=TOY_STRONG/lia-only=TOY_LIGHT → 新正典白皮书分级审计·玩具闸 TG1-TG7 勿混 CI 真闸 gate1-7·proof_grade_audit＋toy_proof_scan）——T 族行与卡 row15 同源同律，非本规格私设。

逐字三行（缩进 4 空格版面·不入 fence 面——自验器 check0 冻结三 fenced 块计数；投运轮取剥除行首缩进后的逐字行，粘贴于 ### ci-domain (additive) 内 C 族 16 行之后）：

    T01 Proof body 仅 reflexivity 闭·展开即证 -> 白皮书TG3 x toy_proof_scan@ZB31
    T02 Proof body 仅 lia 闭·无结构 tactic -> 白皮书TG4 x toy_proof_scan@ZB31
    T03 GRADE 分级标注缺失·或与实际 tactic 不匹配 -> 白皮书TG7 x proof_grade_audit@ZB31

处方对照账（3 行×白皮书闸）：

| 行 | 症候要点 | 处方闸 | 处方要点（白皮书内容指针） | 源锚（白皮书） |
|---|---|---|---|---|
| T01 | reflexivity 玩具证（TOY_STRONG 面） | TG3 | Proof body ≤3 行且仅 reflexivity → 标 C 级禁计 T·KPI 排除（C=vm_compute/reflexivity 证书面·有价不计 KPI） | §三 G3 行（L114）·§二.二 检测算法（L51-76） |
| T02 | lia-only 玩具证（TOY_LIGHT 面） | TG4 | 仅 lia/Lqa/omega 且无结构 tactic → 标 M 级禁计 T·判例 v4 c2_k1_anchor `exists 18; lia` 标 M 正确（exists 系构造性 tactic 非结构推理） | §三 G4 行（L115）·§三.一（L122-124） |
| T03 | GRADE 缺失/错标（假绿面） | TG7 | GRADE 注释缺失=红·与实际 tactic 不匹配=红；伪 T 级（标 T 实 C/M）=false_green 零容忍·机械拒绝 | §三 G7 行（L118）·§七 律 2/3/7（L198-203） |

增量账与自验边界：

- cap 账：TG 块随 C 族同轮投运则 routes 全表 13+16+3=32 行≤64（list 面 query_result cap·§2.4 同径）；后轮投运则 29→32 仍≤64。单行 bytes 均≤240（§2.4 折算界·本轮实测过账）。
- 自验边界：§7 验证器本轮一字不动、范围仍为 C 族 16 行契约（check0 三块计数/check1 键连续/check9-10 CI-K 对咬均不覆盖 T 行）；TG 块投运轮须同轮增设 T 行机械断言（键 T01-T03 连续·目标形白皮书TG<N> x <tool>@ZB31·bytes≤240·闸名∈TG3/TG4/TG7）后始落——同轮换代纪律沿 §4.2 步骤 4。
- 回滚承 §4.3：TG 三行整块删除零副作用（additive-only·13+16 行面自动复原）。

### 3.6 ext 源症候路由行候选追加（E 族·additive-only·20261214 增补）

源=docs/ci-knowledge/ci-knowledge-ext.json 融合入 docs/ci-knowledge/ci-knowledge.json（20261214·counts 42→103：含白皮书 T01-T05 五条＋ext 源外部权威锚 56 条——pathology 7 条 P17-P23 / precedents 27 条 J06-J15＋W11-W27 / taboos 4 条 T25-T28 / calibration_canon 18 条 C07-C24；全部 `ext:{url,quote}` 锚落 `anchors.refs` 并同步 `docs/ci-knowledge/anchor-ledger.jsonl`）。本候选块将 56 条 ext 源条目按数学/工程主题无重无漏聚为 16 族（56/56 全覆），每族立一行代表路由（E01-E16），同族姐妹 id 在覆盖账中全列；既有 frozen head S1-S13、现役 13 行、C01-C16 与 T01-T03 一字不动。

E 族文法（行式与目标面全承 §2.1/§2.2 正形）：

- 行键 E 前缀两位零填充（E01-E16），与现役数字行键（1-13）、C 族（C01-C16）及 T 族（T01-T03）机械互斥。
- 目标文法严格承 §2.1 `<CI-K-[PJWTC]NN> x <gate-face>@<anchor>`：每行 id 均在融合后 ci-knowledge.json 实册；gate-face 仅取 vocab.gates 冻结值 `BUILD` 或 `CERT`（禁取 gate3）且等于对应条目 gate 字段；anchor 取该条目 `anchors.furnace_runs∪commits` 实册一手锚（BUILD 行取 `0914145`·CERT 行取 `49064485420`）。

逐字十六行（缩进 4 空格版面·不入 fence 面——自验器 check0 冻结三 fenced 块计数；投运轮取剥除行首缩进后的逐字行，粘贴于 ### ci-domain (additive) 内 T 族 3 行之后）：

    E01 Salikhov 三阶递推 Poincaré 根限·Vieta 读数与 Jury 整数闭合 -> CI-K-C07 x CERT@49064485420
    E02 Niven 路线 π 无理性 Set 载四槽装配·Q[t] 微分与端点整性 -> CI-K-J10 x CERT@49064485420
    E03 Bugeaud 三族数字结构禁止·hit-versus-size 与 Bailey 2012 边界锚 -> CI-K-J06 x CERT@49064485420
    E04 Banach 代数非交换指数尾界 esp_diff_le_tail·Cauchy 与 bpa_binom -> CI-K-J07 x CERT@49064485420
    E05 planb4_abq map-nth 单步 vm_compute 判决·Qnum 与冻结表 Qeq 交乘 -> CI-K-P17 x BUILD@0914145
    E06 Stoneham α_{2,3} BBP 移位恒等式轨道机械·基-2 正规性等分布桥 -> CI-K-J15 x CERT@49064485420
    E07 piu_mu 逃逸指数前提 Hesc 量化消解·log2_spec 三明治与 dval 正性 -> CI-K-C10 x CERT@49064485420
    E08 μ(π)≤2 幂预算证成与保守锚边界·ZZ μ(π)≤7.103 双向渲染链 -> CI-K-T27 x CERT@49064485420
    E09 π BBP hex 位抽取公式·模幂 spigot 与纯 Z 窗口唯一数字判决 -> CI-K-W15 x BUILD@0914145
    E10 两点 Pinsker 见证常数 p2_c·Canonne KL/TV 界谱与 Boltzmann 收缩 -> CI-K-C15 x CERT@49064485420
    E11 Machin-like arctan 交错尾界·BBP-spigot 双路径逐块余量对齐证书 -> CI-K-J12 x CERT@49064485420
    E12 Chudnovsky 级数二分合并·交叉 GCD 约去规范化与幺半群不变式 -> CI-K-J14 x CERT@49064485420
    E13 星偏差模 EquidistModulus 与数字频率模 NormalModulus 双向代理桥 -> CI-K-C22 x CERT@49064485420
    E14 Champernowne C_b 段式夹逼与显式模 Q(b,T)·pn2ch_main 见证闭合 -> CI-K-P21 x BUILD@0914145
    E15 Zeilberger-Zudilin 笼界 ρ=(3/20)^n·lcm/Φ_n 闭包与 artanh 尾界 -> CI-K-C20 x CERT@49064485420
    E16 arctan Lambert 连分数三项递推对角 Padé·尾连分数与 pade_gapq -> CI-K-P22 x BUILD@0914145

族覆盖账（16 行覆盖全部 56 条 ext 源融合条目·零缺零重）：

| 行 | 症候主题与代表锚要点 | 桥 face | 代表条目及同族全集（按相位） | 源卡（E-EXT-PI*） |
|---|---|---|---|---|
| E01 | Salikhov 型 π 三阶递推 Poincaré 根限·Vieta 读数 `\|N1\|²=512/(27N3)`·Jury 整数闭合与 ε 幂笼 | CERT | CI-K-C07（同族 PH03/CERT：C08/C09/C11·共 4 条） | PI8/PI10/PI16/PI19 |
| E02 | Niven 路线 π 无理性 Set 载四槽装配（Q[t] 微分/端点整性/sin 正性/下界见证·对照 Mathlib4 Cartwright） | CERT | CI-K-J10（同族 PH03/CERT：J11；PH01/BUILD：W13/W14·共 4 条） | PI14/PI15/PI17/PI20 |
| E03 | Bugeaud 三族有限测度数字结构禁止（游程/截断窗/周期块统一 hit-versus-size）与 Bailey et al. 2012 π 实证边界锚 | CERT | CI-K-J06（同族 PH01/BUILD：W11/W12·共 3 条） | PI2/PI5/PI7 |
| E04 | Banach 代数非交换指数级数尾项界 `esp_diff_le_tail`·Cauchy 闭合与 `bpa_binom` 二项式面（MSE 3625270 禁界） | CERT | CI-K-J07（同族 PH03/CERT：J08/J09；PH02/BUILD 禁界：T25·共 4 条） | PI9/PI11/PI12/PI13 |
| E05 | 线性形式通道 `planb4_abqA/B`（n=31..36）`map-nth` 单步 `vm_compute` 判决·ring 归一与 Qeq 交乘判据 | BUILD | CI-K-P17（同族 PH02/BUILD：P18/P19/P20·共 4 条） | PI1/PI3/PI4/PI6 |
| E06 | Stoneham `α_{2,3}` BBP 型移位恒等式轨道机械与基-2 正规性等分布桥（Bailey–Crandall 2002 / Bailey–Borwein 2012 边界） | CERT | CI-K-J15（同族 PH01/BUILD：W19/W20·共 3 条） | PI31/PI32/PI44 |
| E07 | `piu_mu` 逃逸指数前提 `Hesc` 量化消解（`Nat.log2_spec` 三明治·`nescD` 闭式·`dval` 正性与三角一致性） | CERT | CI-K-C10（同族 PH03/CERT：C12；PH02/BUILD 禁界：T26·共 3 条） | PI18/PI21/PI23 |
| E08 | `μ(π)≤2` 幂预算证成边界：保守已证锚 Zeilberger–Zudilin `μ(π)≤7.103...`/`α=8` 与 `uacm_pi_sep/ucreal_pi_sep` 双向渲染 | CERT | CI-K-T27（同族 PH04/CERT：T28；PH03/CERT：C13/C14·共 4 条） | PI22/PI24/PI25/PI26 |
| E09 | π 的 BBP 型 hex 位抽取公式（Theorem 7.2 / Bailey 2006 模幂 spigot）与 `pn3_hex_extractor` 纯 Z 窗口唯一数字判决 | BUILD | CI-K-W15（同族 PH01/BUILD：W16/W17/W18·共 4 条） | PI27/PI28/PI29/PI30 |
| E10 | 两点分布 Pinsker 见证常数 `p2_c` Bishop 界·Canonne KL/TV 界谱与 Gibbs/Boltzmann 收缩族 | CERT | CI-K-C15（同族 PH03/CERT：C16/C17/C19·共 4 条） | PI33/PI34/PI35/PI37 |
| E11 | Machin-like `arctan` 交错级数显式尾界与 BBP-spigot 双路径逐块无歧义余量对齐证书（Bellard `pipcrecord.pdf §3` / `pi_hex_1g_v2`） | CERT | CI-K-J12（同族 PH04/CERT：J13；PH03/CERT：C18·共 3 条） | PI36/PI38/PI39 |
| E12 | Chudnovsky 级数二分合并规范化（SO33618522 交叉 GCD 约去 `fac_remove_gcd`·双循环幺半群与复杂度面） | CERT | CI-K-J14（同族 PH01/BUILD：W21/W22/W23·共 4 条） | PI40/PI41/PI42/PI43 |
| E13 | `C0_EquidistNormal` 星偏差模 `EquidistModulus` 与数字频率模 `NormalModulus` 双向互转与代理桥 | CERT | CI-K-C22（同族 PH01/BUILD：W24/W25·共 3 条） | PI45/PI46/PI51 |
| E14 | Champernowne `C_b` 无条件正规性：段式夹逼·Becher–Graus 离散偏差界与 `pn2ch_main` 显式收敛模 `Q(b,T)` | BUILD | CI-K-P21（同族 PH01/BUILD：W26·共 2 条） | PI47/PI48 |
| E15 | Zeilberger–Zudilin 笼界 `ρ=(3/20)^n`（`σ=17`）：`lcm(1..4n)/Φ_n` 有理闭包与 `artanh` 全正级数 `ln` 括号尾界 | CERT | CI-K-C20（同族 PH03/CERT：C21/C23/C24·共 4 条） | PI49/PI50/PI52/PI55 |
| E16 | `arctan` Lambert/Gauss 连分数三项递推对角 Padé 表·ODE 整系数闭式·尾连分数余项与 `pade_gapq` 严夹逼 | BUILD | CI-K-P22（同族 PH02/BUILD：P23；PH01/BUILD：W27·共 3 条） | PI53/PI54/PI56 |

增量账与自验边界：

- cap 账：E 族 16 行随 C 族（16 行）与 T 族（3 行）同落则 routes 全表 13+16+3+16=48 行≤64（list 面 query_result cap·§2.4 同径·尚留 16 行余量）；单行 UTF-8 实测最大 114 bytes≤240（§2.4 DIV-2 折算硬界）。
- 自验边界：§7 验证器正本一字不动（check0 三块计数/check1-5/check7/check9-10 仍守 C 族 16 行契约）；E 族投运轮须同轮增设 E 行机械断言（键 E01-E16 连续·正则 `^E(\d{2}) .+ -> (CI-K-[PJWTC]\d{2}) x ([A-Za-z0-9-]+)@(\S+)$`·id 存在且 bridge face==条目 gate 且非 gate3·anchor∈条目 `furnace_runs∪commits`·bytes≤240）后始落——同轮换代纪律沿 §4.2 步骤 4。
- 回滚承 §4.3：E 族 16 行整块删除零副作用（additive-only·既有 13+16+3 行面自动复原）。

## 4. refreeze 协议（照 route-table-v2.md 头部冻结纪律）

### 4.1 冻结纪律正源

- route-table-v2.md L26-28 frozen head（S1-S13·Read before acting）：行为第零读不可跳过。
- route-table-v2.md L3：manifest md5 mismatch = stale = never served（fail-loud 出面纪律）。
- decision.json:71 regen_law：derived artifact·curated 字段跨行移位存活·机械行重算。
- decision.json:14 merge_rule：mechanical merge·no human arbitration at seat level（席位只做机械并轨·不做人裁）。

### 4.2 追加五步（投运轮执行序·全过才落）

1. 前置闸 A（知识面·已于 20261213 满足）：S01 ci-knowledge.json 已落盘（schema rocqwash-ci-knowledge/1·pathology 16 条·id 正表=CI-K-P01-P16）；投运轮复跑验证器 check9/check10（id 存在＋桥面=条目 gate＋锚∈条目 anchors）即闸。
2. 前置闸 B（桥面·已于 20261213 满足）：S07 crosswalk 已落盘（gates 七行＋workflow_prechecks annex）；gate 形 face 过 crosswalk 桥面行·非 gate 形 face 过 vocab.gates 词表（§2.1 双闸解析）；复跑验证器 check3（face∈词表且非 gate3）即闸。
3. 追加：仅在 route-table-v2.md `## routes` 节末新立 `### ci-domain (additive)` 子节·逐字粘贴 3.3 候选块；2.3 四律机械断言（追加轮 diff 中 L1-L6/L8-20/L22-24/L26-28 四区零 hunk）。
4. 同轮 refreeze：L1 日期戳换代＋frozen head 节追加一行 `C1-C16: docs/route-ci-extension-v1.md section 3 candidate block (byte-frozen at append round)`；冻结声明与追加同轮同提交，禁半冻结态。
5. 收口：行数账 13+16=29<=64（§2.4）；`python -I tools/doc_lint.py --repo .` 三检查零新 drift；追加轮登记 S15 变更账（CHANGELOG Keep-a-Changelog [Unreleased]）。

### 4.3 回滚正形

追加轮任一闸红：整体删除 `### ci-domain (additive)` 子节（additive-only 使回滚零副作用·13 行面自动复原）；禁部分回滚。

## 5. 注册通道裁决

### 5.1 本轮不注册

- roster 冻结 78：tools/mcp_server.py:288 `SELFTEST_ROSTER_COUNT = 78` 不动；:5641-5643 selftest 断言随行。
- 禁改件清单（decision.json:134 step3 +1 改点清单·注册轮专用，本规格效力范围内全数不动）：tools/mcp_server.py、tests/t_mcp_face.py、docs/CAPABILITY-INDEX.md 工具行、README.md / README.zh.md / docs/mcp.md 计数点（:3 与 :234）、cw.sh 工具表、README-cw.md。

### 5.2 谱系后续轮步骤

- 全数沿 decision.json:130-137 五步闸执行；当前闸态 1.5（git_gate FIRED→deferred maintained）；clearance=并发增量落库→目标点验净→count_guard 79 绿→pilot 四件全过（decision.json:128 pilot battery）→never run sick。

### 5.3 CI 域与注册轮正交

- CI 行投运=route-table 数据面追加（13→29 行·list 面）；注册=skill_query 面入场（roster 78→79）。两轮互不前置、互不包含：CI 行可在注册前先行投运（走 §4 五步），注册轮落地时 list 面含 CI 行不触帽（29<=64）·pilot 第 3 件 query-shape machine check 与 count_guard 均不受影响；禁捆绑成单一原子轮。

### 5.4 决不做法

- 不伪造注册完成面：route-table-v2.md L3 `NOT registered yet` 在 CI 行投运轮逐字保持。
- 不在候选集外私造行：bridge face 限 ci-knowledge.json vocab.gates 词表内值且须等于目标条目 gate 字段；gate3 桥禁造（crosswalk 行 knowledge_ids=[] 未铸待补）；gate5 桥仅当 crosswalk gate5 行 knowledge_ids 含目标 id 时可用（现含 P14/W02）。
- 不用 CI 行承载非 CI 域症候：16 行之外的症候走现役 13 行或后续轮新候选轮（同本规格协议，不得绕过 §4）。

## 6. SOURCES（只读引用·不入典拷贝）

| 源 | 贡献域 |
|---|---|
| D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md | §3 全部：16 病型源（L16-29 表＋L42-43 判例）·coqc 桥锚（L31 fixchain12-20）·洋葱剥离循环（L51-57） |
| D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md | §3.2 桥词表：gate 谱与炉号锚（L19-29 七炉谱·L40-48 wave-2 八至十二炉·L31-36 五关判例）·基线 0914145（L37-38） |
| D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md | C14/C15 桥：闭包断裂族一手证据（L29-30）·异代 .vo 律正形（L45）·DEP-PRECHECK 机理（L33） |
| C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md v2.18 | §3.2 判例行锚（§6·H L436-455·判例 1-8 行位）·§4 禁忌 20/21/23/24（L287-290）·gate3/gate5 未铸待补的缺席实证 |
| D:/CI/CI_Set.md | gate6 锚（L93 run#40）·基线锚（L1 0914145·run 49064485420）·关卡行与现役注（L38-46） |
| D:/ComplexAnalysis/attn/跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md（仓外·跨线资产） | §3.5 全部：TG3/TG4/TG7 闸正形与判例（§三·§三.一）·C/M/T 分级（§二）·检测算法（§二.二）·零容忍律（§七）·proof_grade_audit/toy_proof_scan 候选（§六）·ZB31 役锚（§九） |
| docs/route-table-v2.md（仓内） | §1 现役面全基线（L1-28 实读） |
| docs/ci-knowledge/ci-knowledge.json（仓内·S01 产物） | §1.7/§3：id 正表 CI-K-P01-P16（anchors.line=16..29·42·43 与 §3.4 逐行相等）·vocab.gates 11 值·counts 42 |
| docs/ci-gate-crosswalk.json（仓内·S07 产物） | §1.7/§3.2：gates 七行 knowledge_ids（gate3 空·gate5=[P14,W02]·gate4=[T20,P13,W03]）·workflow_prechecks annex（DEP-PRECHECK 非 gate 收口）·id_derivation_rules P* 律 |
| docs/skillmcp-derivations/decision.json（仓内） | §1.5/§1.6/§4/§5：caps·注册五步闸·闸态·regen_law·merge_rule |
| tools/mcp_server.py（仓内·只读） | §1.4 roster 实证（L287-288·L5641-5643） |
| docs/ci-knowledge/ci-knowledge-ext.json（仓内·20261214 融合入 ci-knowledge.json） | §3.6 全部：外部权威锚 56 条（P17-P23 / J06-J15+W11-W27 / T25-T28 / C07-C24·全落 E01-E16 十六族）·一手锚 `0914145`/`49064485420` 与 `ext:{url,quote}` 锚链（同步 `docs/ci-knowledge/anchor-ledger.jsonl`） |

## 7. 结构自验（本轮已跑·验证器正本）

验证器正本=下方 fenced 块；执行副本=attn/_prm/upg_11_selfcheck.py（自本块逐字抽取运行，防两份漂移）。

```python
#!/usr/bin/env python3
# route-ci-extension-v1 structural selfcheck (rc 0 all green / 9 any red).
import io, json, os, re, sys

DOC = sys.argv[1] if len(sys.argv) > 1 else "docs/route-ci-extension-v1.md"
REPO = sys.argv[2] if len(sys.argv) > 2 else "."
CARD = "D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md"
KNOW = os.path.join(REPO, "docs/ci-knowledge/ci-knowledge.json")
FAILS = []

def check(no, ok, detail):
    print(("PASS" if ok else "RED") + " check%d %s" % (no, detail))
    if not ok:
        FAILS.append(no)

doc = io.open(DOC, encoding="utf-8").read().splitlines()
card = io.open(CARD, encoding="utf-8").read().splitlines()
know = json.load(io.open(KNOW, encoding="utf-8"))

def blocks():
    out, cur, on = [], None, False
    for ln in doc:
        if ln.strip().startswith("```"):
            if on:
                out.append(cur)
                on = False
            else:
                on = True
                cur = []
            continue
        if on:
            cur.append(ln)
    return out

B = blocks()
check(0, len(B) == 3 and "SELFCHECK" in "\n".join(B[2]), "fenced blocks %d (frozen13/candidate/validator)" % len(B))
blk = B[0] if len(B) == 3 else []
cand = [l for l in (B[1] if len(B) == 3 else []) if l.startswith("C")]
keys = [l[:3] for l in cand]
want = ["C%02d" % i for i in range(1, 17)]
check(1, cand and keys == want, "candidate block %d rows keys=%s" % (len(cand), "contig" if keys == want else "broken"))

# check 2: grammar + id CI-K-PNN == row number + bridge face@anchor form
rx = re.compile(r"^C(\d{2}) .* -> CI-K-P(\d{2}) x ([A-Za-z0-9-]+)@(\S+)$")
rows, bad = [], []
for l in cand:
    m = rx.match(l)
    if not m or m.group(1) != m.group(2):
        bad.append(l[:30])
    else:
        rows.append((int(m.group(1)), m.group(3), m.group(4)))
check(2, not bad, "grammar id/row match + bridge form: %s" % ("ok %d rows" % len(rows) if not bad else str(bad)))

# check 3: bridge faces in landed vocab.gates and never gate3
vocab = know.get("vocab", {}).get("gates", [])
face_bad = [r for r in rows if r[1] not in vocab or r[1] == "gate3"]
check(3, rows and not face_bad, "bridge faces in vocab.gates(%d values) and not gate3: %s" % (len(vocab), "ok" if rows and not face_bad else str(face_bad)))

# check 4: per-row byte budget <=240 (80 tokens x ~3B/token, DIV-2 dual-rate)
over = [(l[:3], len(l.encode("utf-8"))) for l in cand if len(l.encode("utf-8")) > 240]
check(4, not over, "per-row bytes<=240: max=%s" % (max(len(l.encode("utf-8")) for l in cand),))

# check 5: frozen 13 rows in this doc == route-table-v2.md L8-20 byte-wise
rt = io.open(os.path.join(REPO, "docs/route-table-v2.md"), encoding="utf-8").read().splitlines()
truth = rt[7:20]
check(5, blk == truth, "frozen 13-row block byte-identical to route-table-v2.md L8-20")

# check 6: source coverage exactly L16..L29 + L42 + L43 AND equals knowledge anchors.line set
src = re.findall(r"\| (L\d{2}) \|", "\n".join(doc))
want_src = ["L%d" % i for i in range(16, 30)] + ["L42", "L43"]
klines = sorted(int(e.get("anchors", {}).get("line", 0)) for e in know.get("pathology", []))
check(6, src == want_src and klines == list(range(16, 30)) + [42, 43], "source coverage == card lines == knowledge anchors.line (16 rows)")

# check 7: additive-only + roster adjudication clauses present verbatim
need = ["一字不动", "SELFTEST_ROSTER_COUNT = 78", "NOT registered yet", "### ci-domain (additive)"]
miss = [s for s in need if s not in "\n".join(doc)]
check(7, not miss, "clause presence: %s" % ("ok" if not miss else "missing " + str(miss)))

# check 8: card ground truth re-read (L16-29 table rows + L42/L43 precedents)
tbl = card[15:29]
tbl_ok = all(l.startswith("| ") for l in tbl) and len(tbl) == 14
c42 = "star_disc 移植范式" in card[41]
c43 = "Qle_QleS iff 桥正典" in card[42]
check(8, tbl_ok and c42 and c43, "QEQ card L16-29=14 rows + L42 star_disc + L43 Qle_QleS: %s/%s/%s" % (tbl_ok, c42, c43))

# check 9: every candidate id exists in pathology and bridge face == entry gate
ent = {e["id"][6:]: e for e in know.get("pathology", [])}
id_missing = ["CI-K-P%02d" % n for n, f, a in rows if "%02d" % n not in ent]
gate_bad = [(n, f, ent["%02d" % n].get("gate")) for n, f, a in rows if "%02d" % n in ent and ent["%02d" % n].get("gate") != f]
check(9, rows and not id_missing and not gate_bad, "id exists 16/16 + bridge face == entry gate: %s" % ("ok" if rows and not id_missing and not gate_bad else str(id_missing + gate_bad)))

# check 10: anchor in entry furnace_runs+commits union (family rows use fixchain12-20)
anchor_bad = []
for n, f, a in rows:
    anch = ent.get("%02d" % n, {}).get("anchors", {})
    pool = list(anch.get("furnace_runs", [])) + list(anch.get("commits", []))
    if a != "fixchain12-20" and a not in pool:
        anchor_bad.append((n, a))
check(10, rows and not anchor_bad, "anchor in entry furnace_runs+commits (family rows fixchain12-20): %s" % ("ok" if rows and not anchor_bad else str(anchor_bad)))

print("SELFCHECK %s (%d checks, %d red)" % ("GREEN" if not FAILS else "RED", 11, len(FAILS)))
sys.exit(9 if FAILS else 0)
```

本轮实跑结果：11/11 GREEN（rc 0）·命令与输出摘录见 ImplOut 回报。

20261213 增补轮（§3.5 T 族）复跑（rocqwash 根执行：python -I D:/ComplexAnalysis/attn/_prm/upg_11_selfcheck.py docs/route-ci-extension-v1.md .）：10/11 GREEN·唯一红=check8——QEQ 卡同日 wave-2/wave-3 增补（mtime Dec 13 21:12·病型表 14→15 行今 L17-31·四判例今 L42-45）致外部 ground-truth 漂移；check8 三子断言只读卡面不读本文件，与 §3.5 增补零关（C 族契约 check0-7/9/10 全绿·含 frozen 13 行字节级不动·check4 max=94 bytes）。卡面移位后 §3.4 源锚与 ci-knowledge.json anchors.line（16..29·42·43）系旧位——resync 归知识侧（S01 复勘）后续轮，本增补轮不动 C 族语义与验证器正本。

20261214 增补轮（§3.6 E 族）复跑（rocqwash 根执行：python -I D:/ComplexAnalysis/attn/_prm/upg_11_selfcheck.py docs/route-ci-extension-v1.md .）：9/11 GREEN（check0-5/7/9/10 全绿·含三 fenced 块计数、frozen 13 行字节级恒等、C01-C16 全契约与 check4 max=94 bytes）；两红均系既有上游基线漂移（check6＝正典 pathology 经 ext 融合由 16 增至 23 条且 P17-P23 无 `anchors.line`，本文件 doc 侧 `src` 仍精确 16 行 L16..L29+L42+L43 零污染；check8＝同 20261213 外部 QEQ 卡移位）。另跑 E 族 16 行机械断言（E01-E16 连续·文法·id 在册·bridge face==entry gate 且非 gate3·anchor∈furnace_runs∪commits·max=114 bytes≤240）与 `python -I tools/doc_lint.py --repo .`（VERDICT: consistent, exit 0）均全绿。
