# 循环规格卷：fix-until-green 迭代环＋分支契约

- 卷面: derivations/derivation-loop-contract.md（本波唯一写入件·写域仅 `D:/ComplexAnalysis/rocqwash/engine/orchestrator/derivations/`）
- 铸造席: 迭代环规格席（iteration-loop spec seat·max 5 rounds）
- 铸造日: 2026-12-12
- 推导纪律: 判据表先铸（§1）→ 逐项评估行（§2）→ 结论＝判据自然读出（§3）·禁主观跳步·分歧两方并录＋判据优先级序机械合并（§4）
- 引擎基面: 本卷只推导契约与接线，不改引擎代码（`rwf_spec.py`/`rwf_run.py` 零触碰·仅引其 docstring 契约）

---

## §0 第零步申报（已载技能＋已读卡＋已读正本）

- 技能装载: `cw-heavy-piece-joint`（v1.0 全文）＋ `cw-ci-sop`（v2.17 现行增量面）——经 Skill 工具本会话装载，申报于首回复。
- 点名卡已读: `C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/mu-gap-verdict-20261210.md`（全 57 行·库内 221 卡中点名命中·实勘命令见 §6）。
- 点名正本已读: `D:/ComplexAnalysis/rocqwash/engine/rwf_spec.py`（docstring 契约 :1-171）＋ `D:/ComplexAnalysis/rocqwash/engine/rwf_run.py`（八段 runner docstring :1-104·RECEIPT_SECTIONS :134-145）。
- 裁决依据源已读: `D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/atoms/routing.jsonl`（RT-01…RT-08 全 8 原子）＋ workflow-mode/cards/skills/crossline 四 atom 文件中轮帽/升级阀命中行（§6 实勘）。

---

## §1 判据表（先铸·每判据带依据锚）

| # | 判据 | 判据内容 | 依据锚（历史判例/误差经济学/覆盖实测） |
|---|------|----------|----------------------------------------|
| C1 | 环条件判据 | 环绿＝工件类型映射闸集**全成员**在**同一盘面一致态**齐证；任一证缺＝环续行。四证（coqc rc/PA/magic/mtime）为合取非析取，缺一即非绿 | cw-ci-sop SKILL.md:130「born-in-place 绿判四件套（缺一即非绿）……只看 EXIT=0 必被假绿穿透」（假绿穿透判例族 E355/T11/E742/E779/E961/r116br·禁忌 4）；rwf_run.py docstring :19-23（rc 对 expect_rc 判） |
| C2 | 轮帽判据 | 同目标重试帽＝**3**；帽是给升级阀的，不是给盲改的 | cw-heavy-piece-joint SKILL.md:109（阈值表「轮帽｜同目标重试 3（帽是给升级阀的·不是给盲改的）」·回归经验值域）；:64 规划卡「预算＝轮帽 3＋单叶帽＋显式 timeout-minutes」 |
| C3 | 升级阀判据 | 同目标**连续两轮失败**→升级派工方（附三要素）；阀在帽内先响，非帽尽才响 | cw-heavy-piece-joint SKILL.md:110（「升级阀｜同目标连续两轮失败→升级派工方（附三要素）」）；:41 N6「分诊＋升级阀未尽→按帽再一轮；已尽→派工方配方」（次序正典） |
| C4 | 同错误判读判据 | 螺旋信号＝**同一错误信息出现 ≥2 轮**；不同错误逐个消灭＝新信息＝健康推进，不计螺旋 | cw-ci-sop SKILL.md 禁忌 16（「三轮 escalate 帽」正确读法·判例 exp/batch-diagnose-before-serial-compile-20261125）；cards.jsonl 原子 batch-diagnose-before-serial-compile-20261125（症状「『三轮 escalate 律』被误读」） |
| C5 | 分支判据 | 分支路由以 round3 routing 原子为准，逐症候一跳到正本，不孤域裁 | routing.jsonl:1-8（RT-01…RT-08·裁决出处 round1-2-discussion 逐字纪要未寻获·出处如实标注）；cw-heavy-piece-joint §〇 联合判定三问（孤域裁决疫苗） |
| C6 | 负例判据 | 盲评判读集＝真例行 ∪ 派发方封存负例行；判席 MATCH 到负例＝判席面破；lane 包禁带 data/ 保盲 | mu-gap-verdict-20261210.md:48「seeds done（≥3 假绿行派发方封存·与第四轮试点集混布设计一致——lane 包按 README §六 禁带 data/）」；同卡 :22「INSUFFICIENT 禁 MATCH」（律一） |
| C7 | 记账判据 | 每轮逐步落 journal 行·行只追加不重写·回放即 resume·判词咬合禁改史 | rwf_run.py docstring :43-65（append-only 五键行契约·resume=replay）；rwf_spec.py docstring :142-158（PH-C9-REPLAY-DIVERGE·idempotency 零重行） |
| C8 | 报告判据 | 每条结论附 path:line 或命令与输出；未实跑记「未运行」；缺口如实标注不代铸 | cw-heavy-piece-joint §4.8 自动化⑧报告标准；cw-ci-sop §4.8/禁忌 10 fail-loud（静默降级禁） |

---

## §2 逐项评估行

**E1（对 ask 第①项·环条件）**
- 实测: ask 点名四证「coqc rc/PA/magic/mtime」与 cw-ci-sop SKILL.md:130 born-in-place 绿判四件套逐项对上——①EXIT=0（无管道真取）＝coqc rc；②日志 Closed＋无 Error 行＝PA（Print Assumptions `Closed under the global context`）；③.vo 存在且头字节 `43 6f 71 21 00 01 60 bc`＝magic（Rocq 9.3.0 现役 `0x160BC=90300`；9.1 历史值 `5f f4` 存史·erratum cw-ci-sop SKILL.md:299）；④.vo 新于 .v/marker＝mtime。
- 误差经济学: 假绿五变体族谱（禁忌 4）每变体都由「只看其一证」穿透——故四证必为合取。
- mtime 单证无证据力（禁忌 8: mtime 法仅哨兵触发器非绿证）——mtime 证只在与其余三证合取时计入。
- 结论行: 环条件＝四证合取（C1）。**通过**。

**E2（对 ask 第①项·工件类型映射闸集）**
- 实测: 「或按 artifact-type 从 index atoms 映射的闸集」在 routing.jsonl 八原子中逐一有映射行（详见 §3.1 表）——.v 编译面/CI 面/回执验收面/语域面/转录面各一跳到闸。
- 结论行: 环条件按工件类型参数化——未映射类型不得进环（无配方不铸造·cw-heavy-piece-joint N2）。**通过**。

**E3（对 ask 第②项·轮帽＋升级阀）**
- 实测: 轮帽 3＝SKILL.md:109；升级阀两败＝SKILL.md:110；阀-帽次序＝SKILL.md:41（阀未尽→按帽再一轮·已尽→派工方配方）；同错误修正＝禁忌 16＋cards 原子；第三轮新证据要求＝SKILL.md:90 红旗「第三轮起无新证据重试同一战术」。
- 历史判例: cards.jsonl batch-diagnose-before-serial-compile-20261125 关键词「三轮帽」症状「『三轮 escalate 律』被误读」——字面 3 轮升级为误读，判据级修正优先。
- 结论行: 帽 3＋阀两败＋同错误判读＋第三轮新证据，四件合立（§3.2）。**通过**。

**E4（对 ask 第③项·分支表）**
- 实测: routing.jsonl 全 8 原子已逐行读取（本会话），分支表 8 行逐一落锚（§3.3）；GAP 律与三腿零证书模板在点名卡 :22/:30/:32/:44/:46 逐条有锚；升级通道四条各有人物/工具面。
- 结论行: 分支表成立（§3.3）。**通过**。

**E5（对 ask 第④项·种子负例整合点）**
- 实测: 点名卡 :48 载明「≥3 假绿行派发方封存·与第四轮试点集混布设计一致——lane 包按 README §六 禁带 data/」——封存主体（派发方）、规模（≥3）、混布时点（第四轮试点）、盲评保持手段（lane 禁带 data/）四要素齐。
- 结论行: 整合点＝盲评相判读集混布（§3.4）。**通过**。

**E6（对 ask 第⑤项·循环记账语义）**
- 实测: rwf_run.py :43-65 journal 五键契约＋resume=replay；rwf_spec.py :142-158 校验行契约＋PH-C9-REPLAY-DIVERGE；workflow-mode 原子「缓存七律四·常量进控制流」（md5 b6105232b0df148088aef4dbf68d2444）载明轮帽属可调常量进控制流·amend 改阈值不动 ask 文本即缓存免废。
- 咬合验证: 「轮帽可调」与「禁改史」两律由 resume=replay 机制咬合并存——改帽不改史，旧轮行按 content_sha256 原样回放 SKIPPED（rwf_run.py:62-65）。
- 结论行: 记账语义成立（§3.5）。**通过**。

**E7（覆盖实测·ask 首命令）**
- 实测: `grep -n "轮帽\|升级阀\|GAP" …/atoms/routing.jsonl | head -6`（ask 点名首命令·逐字执行）＝**空输出**；追加实勘 file（NL-JSON·8 行）＋四 atom 文件轮帽/升级阀命中定位（§6 全录）。
- 判读: 三词面在 routing.jsonl 直命中为零是**实况非缺漏**——轮帽/升级阀概念经 RT-03（症状「两轮修复都失败」·routing.jsonl:3）与 RT-05（点名 mu-gap 卡·routing.jsonl:5）一跳到达；GAP 律全家族在点名卡内（:22/:30/:44/:46）。
- 结论行: 分支表锚位按一跳到达如实标注，不谎称直命中。**通过**（如实标注型）。

---

## §3 结论＝契约正文（判据 E1-E7 的自然读出）

### 3.1 环条件（fix-until-green loop condition）

**定义（绿判）** `GREEN(artifact) ⟺ 闸集全成员在盘面同一一致态齐证`。

**编译类工件默认闸集＝四证合取**（cw-ci-sop SKILL.md:130·缺一即非绿）:

| 证 | 机检内容 | 判读锚 |
|----|----------|--------|
| RC | coqc/闸命令 exit code **无管道真取**，等于闸面声明值 `expect_rc` | cw-ci-sop:130①；rwf_spec.py docstring :66-68（gate.expect_rc int 0..255·非零退码是值非 harness 故障）；rwf_run.py :19-23 |
| PA | 日志尾 `Print Assumptions` 读 `Closed under the global context`，其后无目标回显流；PA 计数一律行首锚定（`^Print Assumptions`）或 log `Closed` 计数并申报口径 | cw-ci-sop:130②＋REPL 假绿律＋§1·C PA-ANCHOREDCOUNT |
| MAGIC | .vo 在盘且头 8 字节 `43 6f 71 21 00 01 60 bc`（Rocq 9.3.0 现役 `0x160BC`·9.1 `5f f4` 存史·erratum cw-ci-sop:299） | cw-ci-sop:130③ |
| MTIME | .vo 新于 .v/marker；mtime 单证无证据力，仅与其他三证合取时计入 | cw-ci-sop:130④；禁忌 8 |

**工件类型→映射闸集（index atoms 一跳表·环按类型参数化）**:

| 工件类型 | 映射闸集 | 原子锚 |
|----------|----------|--------|
| .v 编译/重件 | 先 `abl1_4b_compile`/`rocq_build` 实测炉时与红点 → 逐叶四证门闸（并行互不等待）→ 终局 coqchk＋gate7 收官一次（验证前置分层：vo 探针 mtime＋魔数 → 正典名 grep → 终局） | routing.jsonl:2（RT-02）；cw-heavy-piece-joint N5 |
| CI 症状面 | 先 `ci_triage` 四类分诊（瞬态/内容/注册/自愈真空）→ 盯守 `sentinel_status`/`pushci_status` → 验收对照 cw-ci-sop 六项红线；超 30s 重型审计改走异步票据 tasks_create/tasks_status/tasks_result | routing.jsonl:1（RT-01） |
| 回执/交付验收 | PRM 五点链 pack→盲评→release→score→ledger 全跑 | routing.jsonl:5（RT-05）；mu-gap 卡 :30/:46 |
| 语域清洗面 | 免费席族先产建议稿 → 机检 ai_flavor_detect/norm_lint/gate4_comment_guard | routing.jsonl:7（RT-07） |
| 机算转录面 | Python Fraction 精确算术＋coqc eval 单炮值转录；零浮点·一行可验形 | routing.jsonl:8（RT-08） |

**环动力学**:
1. 环续行条件＝映射闸集任一成员红（任一证缺/闸 rc 不符/判级非 MATCH）→ 修复轮。
2. 环退出条件＝GREEN 全闸集一次齐备（同一盘面一致态·禁拼接历轮证——拼接＝假绿族谱新变体，禁）。
3. 闸执行机制沿用引擎现役形，本卷不另立法: cmd 恒 argv 数组禁 shell 串（rwf_spec.py R3 :98-101）；stdout/stderr 分池双捕——合流曾藏 coqchk 假阴一例（rwf_run.py :19-23）；rc 不符＝RW-E-* 红（rwf_run.py :86-87）；首错早停 `BUILD_MAX_FAILS=1`＋显式 timeout-minutes 禁暗帽（cw-ci-sop 禁忌 18）。
4. 矛盾分支: 三证矛盾形（log Closed＋.vo 新鲜＋EXIT=1）非绿非可判——单道复跑取干净码（cw-ci-sop 红件六桶 4）；矛盾态下环不产出绿判。
5. 硬闸红保持: 哨兵硬闸红禁降级黄档换绿（禁忌 12）——绿唯一合法来源＝存量清偿后闸自然退出；宁可红窗多轮，不买一次假绿。

### 3.2 轮帽与升级阀（round caps＋escalation valve）

**正典四件（按判据优先级序机械合并·详 §4-D1）**:

| 件 | 规则 | 锚 |
|----|------|-----|
| 轮帽 | 同目标重试帽＝**3**；帽是给升级阀的·不是给盲改的 | cw-heavy-piece-joint SKILL.md:109 |
| 升级阀 | 同目标**连续两轮失败**→升级派工方，附三要素必报；修复轮报告缺三要素＝红旗 | cw-heavy-piece-joint SKILL.md:110/:41/:90 |
| 同错误判读 | 螺旋信号＝同一错误信息出现 ≥2 轮才 escalate；不同错误逐个消灭＝新信息＝健康推进，不属螺旋；仅语句面/设计层问题（陈述本身打不过·非机械错）单独上报 | cw-ci-sop 禁忌 16；cards.jsonl 原子 batch-diagnose-before-serial-compile-20261125 |
| 第三轮新证据 | 第三轮起无新证据重试同一战术＝红旗；拆绕/墙族通道短路优先于继续轮 | cw-heavy-piece-joint SKILL.md:90/:41 |

**次序正典**（SKILL.md:41）: 阀响后——分诊＋升级阀**未尽**→按帽再一轮；**已尽**→派工方配方（升级通道见 §3.3 末行）。墙族短路: 同墙族跨 ≥2 代复发→改层裁决（Z 绕道·禁硬磨），不再烧轮（cw-heavy-piece-joint SKILL.md:50；routing.jsonl:4 RT-04）。

**轮帽落位律**（缓存经济学）: 可调常量（热闸阈值/炮帽/轮帽）只放脚本控制流与定装行——amend 只改阈值不动 ask 文本即缓存免废；轮数相关纪律句走条件三元注入保持前段逐字节不变（workflow-mode.jsonl 原子「缓存七律四·常量进控制流」md5 b6105232b0df148088aef4dbf68d2444）。ask 模板联动: 轮次词面属易变值——R2 屏障含 CJK 轮次形（rwf_spec.py docstring :118-120 `counter: \b(round|attempt|iter|rev)[ -]?\d+\b`＋CJK round form）；轮次状态只在渲染期经 path/id 槽进入（rwf_run.py 五段 :24「ask_template rendered with path/id slots only·paths-not-contents」）。

**三要素**: 修复轮报告必须附三要素（SKILL.md:41「三要素必报」/:110「升级派工方（附三要素）」/:129「三要素修复轮」）；三要素内容清单的正典展开在联合总纲/规程，本席装载面未展开——**如实标注，不代铸**。

### 3.3 分支表（branch table·rounding atoms 逐行落锚）

| 触发症候 | 分支处置 | 一跳正本 | 锚（routing.jsonl 行号） |
|----------|----------|----------|--------------------------|
| 编译太慢/又红了/撞超时帽 | abl1_4b_compile/rocq_build 实测 → cw-leafification 八判据拆分序；**叶仍红不直接再拆**，先过 N6 定性 | cw-leafification＋规程 v2.2 | :2（RT-02） |
| 卡住了/两轮修复都失败/阻塞盲磨 | 总决策树 N0→N8 顺序短路下行，不孤域裁；N8 CI 航道 fail-fast＋显式 timeout＋不对称并发＋三捷径增量基线 | cw-heavy-piece-joint | :3（RT-03） |
| CI 又红/空转/PR 霸机 | ci_triage 四类分诊（瞬态/内容/注册/自愈真空）→ sentinel_status/pushci_status 盯守；超 30s 重型审计改异步票据 | cw-ci-sop＋tasks_* | :1（RT-01） |
| 要不要拆/拆几叶/Z 绕道值不值 | 拆绕决策树顺序短路——墙跨代复发（同墙族 ≥2 代）→ Z 绕道改层；负载集中一段→再拆重段独叶；出生违宪方案 N0 先拦 | 规程 v2.2 §2.7/§4.4＋判例卷 II | :4（RT-04） |
| 回执怎么组包/PRM 判级/wound_closed 能不能报 true | PRM 五点链全跑；GAP 律（下表） | mu-gap-verdict-20261210 | :5（RT-05） |
| 活派出去/铸包/两票分工 | cw-wf-dispatch 铸包七步序（先实勘后铸包·禁零实勘铸包）；lane 边界表硬钉分工；wf 模板必带逻辑名＋resolve 映射＋逐字节再生步；P4 修复相/P5 PRM 反馈相 | cw-wf-dispatch | :6（RT-06） |
| AI 味重/黑话洗/gate4 拦注释 | 免费席族（free-english/free-tenpoint）先产建议稿 → 机检 ai_flavor/norm_lint/gate4_comment_guard；免费席禁直改正本·落案权归主会话 | free-english/free-tenpoint agent 面 | :7（RT-07） |
| 把数算准/样点值转录进账 | free-transcribe——Python Fraction 精确算术＋coqc eval 单炮值转录落账；零浮点可复核 | free-transcribe agent 面 | :8（RT-08） |

**GAP 律（mu-gap-verdict-20261210 卡·RT-05 一跳）**:

| 律 | 内容 | 锚（卡行号） |
|----|------|--------------|
| G1 证据律 | 证据不足判 **INSUFFICIENT，禁 MATCH**——过早窗口判 INSUFFICIENT×3＝如实账非失败 | :22/:30 |
| G2 虚报律 | 组包虚报 wound_closed=true 被证据抵触＝判席零容忍拒收（判例: u16 判 MISMATCH/G2/HIGH·escalate·debt_clear=false） | :44 |
| G3 五点链律 | pack→盲评→release→score→ledger 全跑；lane 侧可自跑自入账（ZB24 判例·五点链首次 lane 侧闭环） | :30/:46 |
| G4 缺口承载律 | 缺口不伪造证书——未完成的解析核不设 Admitted，以显式命名前提在装（GAPASUME·缺口即进度单位）；零证书腿走**三腿零证书模板**＝陈述面＋机算第二路＋消费位归因（外发包强制） | :30/:32；cw-ci-sop §1·B |
| G5 组包形律 | PRM 组包 evidence.file 须逻辑名→resolve 映射（绝对路径裸塞＝PRM 本体正确拒收·2/2 判例）；post_deltas 须正典四面标量形 | :36/:38/:44 |

**升级通道（阀响后的落点·按症候选道）**:
1. 派工方回执道: 升级阀附三要素升级派工方（cw-heavy-piece-joint SKILL.md:110）——本工作流席即 `escalate` 工具面。
2. 异步票据道: >30s 重型审计/批量核验改 tasks_create/tasks_status/tasks_result（routing.jsonl:1 RT-01·cw-heavy-piece-joint §4.8）。
3. PRM 判级道: 判席 verdict 带 escalate 级（判例形 MISMATCH/G2/HIGH·escalate·mu-gap 卡 :44）；回执走 RT-05 五点链。
4. 工单配方道: 阀已尽→派工方配方下发（SKILL.md:41 末段；无配方不铸造·N2）。

### 3.4 种子负例整合点（seeded-negative integration point·round-4 pilot）

**点名锚**: mu-gap-verdict-20261210.md:48——「seeds done（≥3 假绿行派发方封存·与第四轮试点集混布设计一致——lane 包按 README §六 禁带 data/）」。

**契约**:
1. **封存主体**: 负例行（≥3 假绿形）由**派发方**封存铸成——被判席/lane 侧禁自铸自评（自评不可证反假绿·自证循环禁）。
2. **混布时点**: 第四轮试点起，盲评相（judge leg）的判读集＝真例行 ∪ 封存负例行；judged set 混布后判席**不可分辨**负例（盲评保持）。
3. **盲评保持手段**: lane 包按 README §六 禁带 data/——数据面不随 lane 下发，负例内容只存派发方卷。
4. **机械判据**:
   - 判席对负例行返回 MATCH＝判席面破（无充分证据仍 MATCH·违 GAP 律 G1）→ 该轮判席腿**硬红**（禁忌 12 口径·禁降级），判席面不得计绿；
   - 负例行被逮（INSUFFICIENT/标注形）＝反假绿探针在活 → 该项过；
   - 真例行判级不受混布影响——INSUFFICIENT 禁 MATCH 对全部行同一适用（卡 :22）。
5. **环效应**: 判席腿未过负例电池→判席面自身进入同一 fix-until-green 环（独立轮帽与阀·环按面递归，非只 .v 面）；判席修复轮同落 §3.5 记账。

### 3.5 循环记账语义（loop journaling semantics·每轮一行·禁改史）

**行形（正典五键·rwf_run.py docstring :43-60/JOURNAL_KEYS :124）**: 环每轮逐 settled 步落一行 JSONL:

```json
{"step_id": "...", "kind": "intake|gate|seat|prm|receipt",
 "content_sha256": "<hex of deterministic content bytes>",
 "result_ref": "<engine-relative path>#<TAG>",
 "ts_kind": "first-local-timestamped-event"}
```

**语义七条**（全部为引擎现役契约的读出·本卷不另立法）:
1. **每轮一行**: 环的每轮按其 settled 步（闸跑/席落/判级/回执）逐行落卷；step_id 文法自 wave id 派生（rwf_spec.py docstring :18-19）——轮序由 step_id 命名承载，**禁烘进 ask 模板**（R2 易变值屏障含 CJK 轮次形·rwf_spec.py :118-120）。
2. **只追加不重写（禁改史）**: rows only ever appended；本席/引擎从不重写或截断非自写卷（rwf_run.py :56-58；rwf_spec.py :150-151）。
3. **末行现结算**: 同 step_id 的最后一行＝该步现结算（rwf_run.py :58）；修复轮新行以新 content_sha256 追加——改了什么，新行自证。
4. **回放即 resume**: content_sha256 与 settled 行相等→SKIPPED-settled 沿用 settled result_ref；内容不同→新跑＋新行；回执如实双计（rwf_run.py :62-65）。
5. **判词咬合**: 同 spec_sha256 下 fresh verdict ≠ settled verdict＝红 **PH-C9-REPLAY-DIVERGE**·且不追加任何行（rwf_spec.py :152-156）——环不得改判历史，分歧响亮上报。
6. **零墙钟入卷**: ts_kind 恒量 `first-local-timestamped-event`·任何 wall-clock 值不入卷（rwf_run.py :53-55）——回放卷不携易变值。
7. **分卷纪律**: 校验器行（rwf_spec）与执行行（rwf_run）分文件落卷——混卷＝纪律破·按行号点名（rwf_run.py :59-60；rwf_spec.py :142-148）。

**轮帽变更×禁改史咬合**（判据 E6 咬合验证读出）: 轮帽属可调常量进控制流（workflow-mode 原子缓存七律四）——amend 改阈值不动 ask 文本→旧轮步 content_sha256 不变→resume=replay 原样 SKIPPED，历史轮行零废零改；「轮帽可调」与「禁改史」两律由 resume=replay 机制咬合并存，无冲突。

**PRM 反馈行落位**: 引擎对每次 PRM/MCP face 调用落一行九字段五类反馈行（FEEDBACK_KEYS call_point/rubric_ver/kind/what/evidence/suggestion/seat/actor/batch·FEEDBACK_KINDS worked/broken/doc-gap/missing-feature/feature-request·rwf_run.py :127-132）落 `journal/<wave-id>.feedback.jsonl` 或注册 feedback_sink（rwf_run.py :67-75）——本卷 §3.3 各 PRM 道分支的反馈行均循此机制件回流。

---

## §4 分歧录与机械合并（两方并录·判据优先级序）

| # | 分歧 | 甲读法 | 乙读法 | 优先级依据 | 机械合并结果 |
|---|------|--------|--------|------------|--------------|
| D1 | 「三轮 escalate 律」读法 | 字面: 满 3 轮即升级 | 修正: 同一错误 ≥2 轮才螺旋·换错误＝新信息＝健康推进 | cw-ci-sop 禁忌 16 为「违者即停」级；轮帽阈值为经验值（cw-heavy-piece-joint §八自承「一切阈值为经验值非机制推导」）；cards 原子明记「被误读」 | 阀＝同错误两败（硬）；帽＝3（预算界）；第三轮起同战术需新证据（SKILL.md:90）——三件并行不互代 |
| D2 | 四证 vs 五证广度 | ask 点名四证 | REPL 假绿律列编译五证（另含日志零 Error） | 无实冲突: 绿判四件套第②证本就捆绑「日志 Closed＋无 Error 行」（cw-ci-sop:130） | 采用四证命名（与 ask 对齐）·PA 证内涵含零 Error 行·五证面作为四证②的展开注记 |
| D3 | expect_rc 单值 vs 退码污染矛盾形 | 闸声明唯一可收退码 | 三证矛盾形（Closed＋vo 新＋EXIT=1）需单道复跑取干净码 | 互补两域: 前者是闸形规范（rwf_spec.py :66-68）·后者是病理处置（红件六桶 4） | rc 证＝「rc==expect_rc 且无证间矛盾」；矛盾态触发复跑分支·永不判绿（§3.1 条 4） |
| D4 | 阀响时点 vs 帽尽时点 | 阀响即升级走人 | 阀响后帽未尽还可再一轮 | SKILL.md:41 为次序正典（「分诊＋升级阀未尽→按帽再一轮；已尽→派工方配方」） | 阀先响·升级材料随行；帽未尽可按帽再磨一轮·已尽即转派工方配方；墙族跨 ≥2 代短路优先于余帽（§3.2 次序正典） |

---

## §5 PRM/MCP 反馈行（本波如实）

- 本波（迭代环规格席）**未调用任何 PRM/MCP face**——全部工作为文件读＋grep 实勘＋技能装载（命令清单见 §6）。
- 故本波落反馈行数＝**0**（如实·不虚铸反馈行；虚报＝G2 律同罪）。
- 机制件已在引擎: 九字段五类反馈行落 `journal/<wave-id>.feedback.jsonl`（rwf_run.py :67-75）——后续波凡调用 PRM/MCP 面必循此落行随执行卷回流。

---

## §6 验证实录（本会话实跑命令与输出）

| # | 命令（逐字） | 输出/判读 |
|---|--------------|-----------|
| V1 | `grep -n "轮帽\|升级阀\|GAP" "D:/ComplexAnalysis/attn/任务协调系统/round3-语料库-20261212/atoms/routing.jsonl" 2>/dev/null \| head -6`（ask 点名首命令） | **空输出**（exit 0·无匹配）——如实记录为 E7 |
| V2 | `ls -la …/atoms/` | routing.jsonl 10445 B 等 10 件在盘 |
| V3 | `file routing.jsonl && grep -c "" routing.jsonl && head -3 routing.jsonl` | "New Line Delimited JSON text data"·8 行·RT-01/02/03 头三行实读 |
| V4 | Read routing.jsonl 全卷 | RT-01…RT-08 八原子逐行过（本卷 §3.3 锚源） |
| V5 | Skill 装载 ×2 | cw-heavy-piece-joint v1.0 全文＋cw-ci-sop v2.17 增量面装载成功 |
| V6 | `ls …memory/ \| grep -i "mu-gap\|loop\|round\|cap"` | mu-gap-verdict-20261210.md 命中（库 221 卡） |
| V7 | `find D:/ComplexAnalysis/rocqwash -name "rwf_*.py"` | engine/rwf_spec.py·engine/rwf_run.py（旁见 install/hooks/rwf_live_hook.py·rwf_run.py.bak-pre-v01-20261212） |
| V8 | `wc -l rwf_spec.py rwf_run.py` | 876 行 / 1886 行 |
| V9 | Read mu-gap-verdict-20261210.md 全卷 | 57 行全读（GAP 律 :22/:30/:32/:44/:46·负例种子 :48·GAP-[ROUND3] :50·rwf 收队 :52/:54） |
| V10 | Read rwf_spec.py :1-180 | docstring 契约全读（spec 形/R1-R6/易变值屏障/journal/exit codes） |
| V11 | `grep -n "SEGMENT\|…" rwf_run.py`＋Read rwf_run.py :1-150 | 八段序 :13-41·journal 契约 :43-65·反馈契约 :67-75·RECEIPT_SECTIONS :134-145·JOURNAL_KEYS/STEP_KINDS/FEEDBACK_KEYS :124-132 |
| V12 | 四 atom 文件轮帽/升级阀定位 | cards.jsonl:1·crossline.jsonl:1·skills.jsonl:1（含升级阀）·workflow-mode.jsonl:2 |
| V13 | atom 上下文抽读 | 缓存七律四原子（md5 b6105232…）·cw-leafification 原子「轮帽 3 升级阀」·batch-diagnose 原子「三轮帽/被误读」 |
| V14 | `grep -n "三要素\|INSUFFICIENT\|三腿" …SKILL.md …mu-gap-verdict-20261210.md` | SKILL.md:41/:90/:110/:129·卡 :30/:32 |
| V15 | `grep -n "轮帽\|同目标重试\|born-in-place 绿判四件套\|43 6f 71 21" …SKILL.md …SKILL.md` | cw-heavy-piece-joint:41/:50/:64/:84/:89/:109；cw-ci-sop:130/:298/:299（magic erratum） |

---

## §7 诚实边界（未跑/未寻获/开放债·不代铸）

1. **未跑**: 引擎 selftest（rwf_run selftest 12/12 为 v0.1 收队卷面记录·mu-gap 卡 :52——本波未重跑·本波零引擎代码改动故不触发）；任何 gate 实执行；coqc 实编——本席为推导席·无工件过环。
2. **未寻获**: 「轮帽/升级阀/GAP」三词面在 routing.jsonl 直命中＝零（V1 实测）——概念经 RT-03/RT-05 一跳到达，分支表锚位已如实标注一跳形；「三要素」内容清单在正典（联合总纲/规程）未入本席装载面——只登记必报要求与指针（SKILL.md:41/:110/:129），不代铸内容。
3. **既有开放债（本卷不新增不代清）**: rwf PRM 收口 faces 路径定装债（正典＝PRM-发行包-20261212/faces·mu-gap 卡 :52/:54 两证）；A/B/C 族标签 GAP-[ROUND3]-INTAKE-ABC-FAMILY＋第六例外判据 GAP（候正典文本落盘·卡 :52）。
4. **诚实声明**: 本卷全部阈值（轮帽 3/阀两败/墙族 ≥2 代）为回归经验值引用，非机制推导（cw-heavy-piece-joint §八）；跨仓未检验——用前按现行盘面核对。
