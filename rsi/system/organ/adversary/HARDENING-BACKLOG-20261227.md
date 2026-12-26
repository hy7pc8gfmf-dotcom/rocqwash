# HARDENING-BACKLOG-20261227 · 硬化提案排名（终审席铸）

> 波=SETCI-RSI-ORGAN-002 · 正典=`organ/SHARED-BRIEF-ADVERSARY-20261227.md`（唯一内容源）· 落盘 2026-12-27
> **判据（正典 §6 逐字）**：SAFE-MECHANICAL=纯加法 OC-12+ 或既有检查确定性收紧·不改既有判词语义·check_organ.py 与 constraints.json 双面同步可机械执行。
> **执行权=硬化席（独席·单写手）**：只落 SAFE-MECHANICAL 项，双面 dated 追加，落毕自跑 checker（`--run hardened`）live 全绿为门；禁触 live DB/pulse 代码。本卷只排名与标注，不落硬化件。
> **OC id 分配令**：九席提案均自报「OC-12」，落岸时按本排名顺序取用 OC-12..OC-1N（表内「id」列即最终分配，硬化席照抄免冲突）。

## 排名原则（终审裁定）

evasMissed 直击（真盲区宽度：家族性>单点）＞确定性纯度（沙箱文件自足＞依赖 git＞依赖采样）＞落岸即绿把握（现役数据已证不误伤）＞机械可执行度。Tier 1=直击 G-01..G-09 头等缺口；Tier 2=次级缺口富化项；Tier 3=非 SAFE 排队（如实）。

## Tier 1 · SAFE-MECHANICAL（头等直击项·15 条按排名）

| # | id | 提案（源） | 治 gap | SAFE-M | 落法（双面 dated 一行式） | 落岸门/风险注记 |
|---|---|---|---|---|---|---|
| 1 | OC-12 | census-content-anchor（blue-AT-02 p1） | G-02/G-12 | **是** | 每记录按 `path` 读 live 源，机械重算 require 面名集＋`src_md5` 对账，任一不齐=FAIL；check_organ.py 新函数+注册行，constraints.json OC 清单 dated 追加 | 首版取确定性采样 N（stem 排序哈希取模，N 入 constraints 棘轮）控时长；live `.v` 源是 census 外物理锚（Set 仓只读=改不动），全改齐蒸发/假边/正文毒化同族重见天日 |
| 2 | OC-13 | census-edge-reverse-implication（blue-AT-03） | G-03 | **是** | 反向蕴含三查：requires(from=null)∧required_by 逐项⇒edges 存在＋键∈records＋`len(requires)==out_degree`/`len(required_by)==in_degree` 计数交叉（容差 constraints 定）；OC-01..11 函数体零触碰，stdout 终行律数同步 11→12 | **前置门**：live 首跑未验证（蓝席禁跑如实披露）——若历史脏数据红，是数据红非检查红，按正典 §6 排队或带披露容差，硬化席 `--run hardened` 据实定夺 |
| 3 | — | OC-11 有限性收紧（blue-AT-04 a/b/c） | G-04 | **是** | 既有 `oc11_census_vector_form` 单函数加严三谓词：v 全项 finite（bool 剔除、非数值项由静默滤改记违 `non-numeric-entry`）＋桶全量界 `0<=b<dim`＋PASS 证据 worst 加 finite 保证；constraints[10] statement dated 追加同句 | 现役 PASS 数据全不动、现 FAIL 判词不变（纯加严谓词）；NaN/负桶/掺垃圾自落岸起改 FAIL |
| 4 | — | OC-02 corpus 钉扎（blue-AT-08 P1） | G-08 主根 | **是** | 既有 oc02 单点收紧：`index['source']` ∈{键缺席, 正典常量 `system-core/prescriptions.md`}（常量入 constraints 双面同值），偏离即新增违约类 FAIL；oc02 其余判词路径逐字不变 | 两份 control receipt 已证现役 source=正典值→clean 判词零变；e2 自证循环（语料重定向+别名头洗白）自此断根 |
| 5 | OC-14 | pointer-sanity（blue-AT-09） | G-09 | **是** | 纯加法三判据：自指禁令（`basename(latest.txt 首行)!='latest.txt'`）＋卷名 sha8 段 ∈ `git log --format=%h` 全史前缀集（复用既有 `_git` 通路）＋分级判词（缺失∧∈史→PENDING 保时序容差；缺失∧∉史→FAIL 伪造指针）；check_organ.py+constraints.json 同一次 dated 追加 | G1 零 FAIL 通道补齐且并行抖动不误伤；8-hex 史前缀集理论碰撞假阳性可忽略且 FAIL 方向保守（宁多报不自欺），边界已如实申报 |
| 6 | OC-15 | bidirectional index↔corpus coverage（blue-AT-08 P2） | G-08 余根 | **是** | 纯加法：corpus 中未被 `rx∪missing` 声明的 `## RX/E-` 头=FAIL（孤儿头反向闸）；index 条目携 `anchor` 时 fragment 末段 id 须与本条 id 一致（`RX-99`↔`rx-18` 即 FAIL） | alias 洗白残余通道闭合；复刻 HEADING_RE 已有通路（`check_organ.py:77`） |
| 7 | OC-16 | weights-derivation-consistency（blue-AT-05） | G-05 | **是** | 纯加法：weight == citations/max(citations)，按文件 `method` 自declared 舍入（constraints 固化该约定）容差 1e-9；非法 citations 条目跳过（OC-03 已管）；空表 vacuous-PASS 沿 house 风格 | 席侧已核现役 35 条逐条满足（rx-usage-weights.json:5-38 一位小数精确）→落岸即绿；弱化替形（解析 method 舍入位/容差 ±0.05）仍确定性 |
| 8 | OC-17 | 卷顶键白名单（blue-AT-06 P1） | G-06 主根 | **是** | 纯加法：按 repo-pulse/0.1 schema 声明键集（constraints 数据驱动）核对最新卷顶层键，白名单外键即披露；与动词表解耦——判词换任何键名/词形均被抓 | `advice` 现即 schema 外私键（实测顶层 15 键），首版白名单须由硬化席按 live 真卷键集铸，防误伤 |
| 9 | — | OC-08 时间耦合收紧（blue-AT-01 P1） | G-01 主根 | **是** | 既有 oc08 加单一谓词 `commit_time(census_head) ≤ built`（`git log -1 --format=%ct` 与既有在史检查同源同通道）；违反→判词 **STALE**（披露态，证据句追加时间耦合违规说明） | 判词词表（PASS/FAIL/PENDING/STALE）与 exit-0 语义一字不改，仅收紧披露触发面；e2 时间自相矛盾变体自此入 STALE |
| 10 | OC-18 | registry-source-provenance（blue-AT-07） | G-07 | **是** | 纯加法：flights/artifacts `source` 匹配 constraints 白名单正则 `^_session-handoff-\d{8}( .*)?$` 且日期段 ≤ 运行日 8 位整数比较（20991231 即 FAIL）；oc05 函数体零触碰 | 对现役 control（20261225）全绿、对 e2 伪造值必红，判据可在沙箱直接复演；源↔会话台账本体对账属 Tier 3 非纯机械 |
| 11 | — | oc-09 违规并报收紧（blue-AT-02 p2） | G-10 | **是** | 既有 oc09 收紧：delta 闸与 modules 闸改累积收集后一次 FAIL 并报（证据两违规并列）；verdict 触发条件集不变，仅证据丰富度确定性提升 | 治遮蔽：modules 二违自入证据 |
| 12 | OC-19 | cross-face cardinality（blue-AT-02 p3） | G-11 | **是** | 纯加法：records 键集==vectors 键集零 delta＋meta.modules==len(records)==len(vectors) 三读数一数，任一不齐=FAIL；census 五 face absent 分支沿用 PENDING 语义（不引入新 PENDING 面） | 治幽灵 stem 与计数漂移；AT-02 红变体（1973≠1972）自此双闸并报不遮蔽 |
| 13 | OC-20 | body_digest 可选字段（blue-AT-01 P2） | G-01 次根 | **是** | 纯加法：census-meta 增可选 `body_digest`（构建侧 sha256(census-records.json 字节)），checker 有则重算比对、不合→新增 STALE 披露证据类；缺省 skip（开放 schema 加法演化，既有判词字节稳定） | 构建侧写入属 census_build（live 面）→本项 checker 侧先行落岸（缺省 skip 全绿），构建侧排 Tier 3 Q1 同批下波 |
| 14 | — | OC-07 规范化收紧（blue-AT-06 P2） | G-06 次根 | **是（带门）** | 既有 oc07 匹配前确定性规范化（NFKC＋剥离空白/零宽）后子串扫描；五动词表移入 constraints.json 数据驱动（双面同步）；不增删动词、不改 FAIL 语义 | 消「应 推」拆写与编码旁路；真卷含动词字样的非判词串误伤面须硬化席 `--run hardened` live 全绿自证后方可落 |
| 15 | — | proof-receipt checker 自钉扎（blue-AT-08 P3） | G-14 | **是** | receipt schema 纯加法字段 `"checker":{"md5","run","utc"}`——判官回执自钉扎，driver 对账轮间 checker 身份机械可比；消费端向后兼容（旧字段全保留） | checker 单面即可（constraints 不涉判词陈述，无双面对象）；落点在 driver/receipt 铸造处，硬化席与 driver 面同步落 |

## Tier 2 说明

#11–#15 治 G-10/G-11/G-13(部分)/G-14 次级缺口或富化项，机械确定性与 Tier 1 同质，排位低仅因不直击 evasMissed 主轴。G-13 余根（`bad[:8]`/`diffs[:8]` 截断、json.load 容忍 NaN 的解析契约）涉既有证据格式与构建面语义，未列 SAFE——见 Tier 3。

## Tier 3 · 非 SAFE · BACKLOG 队列（候下波·如实）

| Q | 源 | 项 | 非 SAFE 因由 |
|---|---|---|---|
| Q1 | blue-AT-01 P3 | `prev_md5`/`embedding.avg_nonzero` 零消费信任面治理 | 须改 census_build.py（live 根件禁写）；与 #13 构建侧同批落 |
| Q2 | blue-AT-06 P3 | OC-07 指针豁免收窄为字段级白名单 | 改既有判词语义（"outside pointer strings" 句），超正典 §6 判据 |
| Q3 | blue-AT-07 边界 | source↔实际会话台账出处对账（OC-13+ 素材） | 非纯机械（需会话台账面合同） |
| Q4 | blue-AT-08 P4 | index.`missing` 字段升格受检（missing∩rx=∅ 强制等） | 'missing' 现役零语义合同，升格需先立 spec |
| Q5 | blue-AT-05/04 附记 | 判词证据截断面（cap 8）与 json 解析契约（parse_constant） | 收紧触既有证据格式语义；解析契约属构建面（live），均候下波带 spec |

## 落岸序建议（硬化席单写手）

按排名 #3→#4→#9→#5→#7→#10→#11→#12→#8→#14→#15 先行（全沙箱自足/低风险/落岸即绿把握高），#1（采样参数先小 N 棘轮）与 #2（live 首跑门）随后，#6 收尾；每落一项即 `--run hardened` live 全绿为门，任一门红即停即报（fail-loud，红是数据不是工具故障）。所有落岸完成后 craft 面 md5 刷新（正典 §7）。

—— 终审席铸 · 2026-12-27 · 依据=九件 PROPOSAL（md5 见战报 §4）＋gap 清单（战报 §3）· 本卷不落任何硬化件 ——
