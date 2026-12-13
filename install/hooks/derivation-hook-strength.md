# 钩子强度推导卷（hook-strength seat · 20261212）

> 推导卷即裁决卷。判据表先铸后判；每档位结论必附判据行（判据编号＋逐条评估行）；禁主观跳步；
> 两席结论不同时判据行并录，机械合并按预定义优先级序（§2 末），禁临场裁。

## §0 第零步申报

- 技能已载：cw-heavy-piece-joint（v1.0 全文）＋ cw-ci-sop（v2.17 现行增量在卷）。
- 卡已读：mu-gap-verdict-20261210.md 全文 53 行（根=C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/）。
- 首查实跑（ask 点名·逐字）：`grep -n "zero_tolerance\|false_green" /d/ComplexAnalysis/rocqwash/docs/prm-calibration-ledger.jsonl 2>/dev/null | head -4` → 命中行 1-4（PRM-FC-JUDGE-1/2/3＋PRM-zt20c-1）。
- 写域勘验：`ls -la D:/ComplexAnalysis/rocqwash/install/hooks/` → 空目录（total 0）——本卷为该目录第一件；bak 先行不适用（无既存件可备份）。

## §1 输入面（全部实测在卷）

| 证据 | 来源 | 要点 |
|---|---|---|
| ledger 首查 4 行 | prm-calibration-ledger.jsonl:1-4（20 行全量） | 行1 false_green=2/false_cut=0/refusal 6(30%)→verdict=not-admitted（注：假绿两发归零申报包设计伤·L2 裁定）；行2-3 false_green=0（假绿结构性清零）；行4 zt20c agreement=1.0 |
| ledger 全量 20 行 | 同文件 :5-20 | false_cut 字段 13 行全零；行11 WHEART fc_hit=1/fc_false_green=0；行20 PUSH21 **fc_score_false_green=1** 且 push_landed=0/dance_abort_at_relax=1（seed 命中即拦发射的现役实录）；行6 NORM21 fc_score_refusal=1 且 gate4_pass_after_judge_rerun=21/21（疑似误拦→复核收敛实录） |
| 点名卡 | mu-gap-verdict-20261210.md:44 | ZB22 W0 组包虚报 wound_closed=true 被证据抵触→判席零容忍拒 MATCH＝防线实弹；**反向判例正本：D:\PRM-发行包-202611 目录＋zip 双双 20261212 被他侧清移（非我手）→自回传套件复原·selftest rc0**；ledger 词表 rc9 两发＝schema 严格性实弹·手误 18→27 补正行两 id 并录禁改史 |
| 点名卡 | 同卡 :22 | prm_ledger schema 8 字段严格（未知字段 rc9）——未知词元即发即显 |
| 点名卡 | 同卡 :50 | GAP-ROUND3 环境地质普查：双宿主技能镜像 md5 分叉/公共数据文档双版/CI_INDEX 两代并存/防漂移闸 builder 缺失（0-drift 未证）——索引漂移常发且多为环境侧因 |
| 技能正本 | cw-heavy-piece-joint §三耦合表 | 「第零步缺申报→缺报/虚报 skillsLoaded/cardsRead/triageNotes＝废单机械拒收重派——**不靠人工盯**」（直接判令机械面接管） |
| 技能正本 | cw-heavy-piece-joint §五阈值表 | 升级阀：同目标连续两轮失败→升级派工方（法定无印必经道） |
| 技能正本 | cw-ci-sop §4 禁忌 12 | 硬闸红保持铁律——禁降级黄档换绿（闸面作假＝假绿第七变体） |
| 技能正本 | cw-ci-sop §1 v2.4.3 L13 | 假绿三形态：scope 假绿/申报背离/虚报收工（B03 判例——回执虚报已定型假绿家族） |
| 技能正本 | cw-ci-sop §R R5/L11/L12 | 修复属写操作经主会话；在用运行体锁死律；runner 重启 env 复刻律——不可逆写操作面判例族 |

**判例 ID 缺口（如实）**：ask 点名判例 `fc_zb20`/`fc_zt21` 三查零命中——①ledger 20 行全量 `grep -n "fc_zb20\|fc_zt21"` 无命中；②卡库根全扫 `grep -rln` 无命中；③点名卡全文无命中。不虚报：假绿家族锚以在卷近亲判例代（ledger 行1/行11/行20＋mu-gap:44 ZB22）。该 ID 候主会话补锚（非本席写域）。

## §2 判据表（先铸后判·每判据三锚：历史判例/误差经济学/可逆性）

| # | 判据 | 机械判定形 | 历史判例锚 | 误差经济学 | 可逆性分析 |
|---|---|---|---|---|---|
| C1 | **B-reversible**（被拦动作可逆/幂等） | 误拦恢复＝一次重申报/重派/补印重发，零副作用 | mu-gap:44（发行目录清移→复原 selftest rc0＝可逆恢复实录）；ledger 行1→行2（not-admitted→结构修复重跑，false_green 2→0） | 误拦单价＝分钟级重申报；漏放单价＝带伤裁决流入下游（ZB22 W0 虚报→整轮 MISMATCH/escalate，mu-gap:44） | 重申报幂等：typed 字段重填/账行追加（禁改史）皆无破坏性副作用 |
| C2 | **B-zero-tolerance-class**（所防失效属假绿家族） | 失效族∈{验证面作假，闸面作假}＝绿判无实证/申报背离实测/虚报收工 | PRM 律：ledger 行1 false_green=2→not-admitted；cw-ci-sop 假绿三形态（B03）＋禁忌 12；mu-gap:44 零容忍拒 MATCH | 假绿单价按用户令无穷大（零容忍·不可频率折价）；误拦单价有限可计 | 族判定非成本判定；族边界窄义：仅假绿家族命中，非一切错误扩族 |
| C3 | **B-measurable**（误拦率可自台账实测且 < 阈值） | false-block/false-cut 计数在 ledger 可读且无结构性必经道撞闸 | ledger 20 行 false_cut 全零（0/13 行带字段者）；refusal_rate 30%→0% 收敛（行1-3）；行6 fc_score_refusal=1→复核 21/21 收敛＝误拦可测可纠 | 误拦率结构性高（法定必经路径撞闸，如升级阀）则判据不立；阈值随台账逐行回归更新 | N/A（测量判定） |
| C4 | **B-blast**（钩子自身失效爆炸半径有界） | 单任务/单裁决级失效面；钩子自身 bug 降 warn fail-open；零网络 | 正锚：PRM 链缺席不阻业务（mu-gap:34「fail-loud 未判…不阻」·:50 盲评未判实质由电池+审计承载）；反锚：会话入口闸自身失效＝全会话停摆面（cw-ci-sop §R2 控制台击杀判例 0xC000013A＝控制面误动伤实录） | 钩子自身 bug 期望损失＝P(误触发)×停摆面；warn 降级天然无阻断副作用＝爆炸半径下界 | 降 warn 重放可逆 |

**决策规则（预定义·禁临场裁）**：block iff C1∧C2∧C3∧C4；否则 warn。
**合并优先级序（两席结论不同时）**：C2 > C3 > C4 > C1（家族判定优先于测量判定优先于爆炸面判定优先于成本判定）；判据行并录后按此序取高优先级判据的裁定，不新增临场权衡。

## §3 五钩点逐判据行评估

### (a) 会话起点索引陈旧（index-staleness at session start）→ **warn**

| 判据 | 评估行 | 锚 |
|---|---|---|
| C1 | 立——索引再生成幂等（registry_regen 面；复原 selftest rc0 实录） | mu-gap:44 |
| C2 | **不立**——索引陈旧所致失效＝信息漂移/空转轮次，非验证面假绿；判定闸（gate 系/PRM）独立在位，陈旧索引不产生假绿裁决。反向判例正中：发行目录清移＝索引漂移非席过错；GAP-ROUND3 八源分叉多为环境侧因——会话起点即 block＝把环境侧因记到席头＝结构性冤案面 | mu-gap:44/:50 |
| C3 | **不立**——漂移事件可数但 0-drift 未证（防漂移闸 builder 整目录缺失），误拦率基线不在卷，无法证 < 阈值 | mu-gap:50 ③ |
| C4 | **不立**（边缘）——会话入口闸自身失效＝全会话停摆面（爆炸半径最大档） | §2 C4 反锚 |
| **档位** | **warn**（1/4）。降级动作：起点索引探针出 WARN 行（陈旧件名＋建议 regen），不阻断 | |

### (b) 任务无第零步申报（task-without-intake）→ **block**

| 判据 | 评估行 | 锚 |
|---|---|---|
| C1 | 立——废单＝机械拒收重派，重申报幂等零副作用；且正本立法语「不靠人工盯」＝机械面接管即立法本意 | cw-hpj §三 |
| C2 | **立**——所防失效＝申报背离/虚报收工＝假绿第三形态（B03 回执虚报判例定型）；ZB22 W0 虚报 wound_closed=true 被证据抵触＝判席零容忍拒 MATCH 防线实弹。typed 三字段正是防虚报第一道，缺位即后续验收链锚点缺失 | cw-ci-sop L13；mu-gap:44 |
| C3 | **立**——机械判据＝typed 字段空判（确定性谓词），误拦率＝解析 bug 率可数；refusal/refusal_rate 本身是 ledger 一等字段（行1 30%→行2-3 0% 实测收敛）；本 ask 第零步条款「为空＝废单」判据零歧义 | ledger:1-3 |
| C4 | **立**——爆炸半径＝单任务废单重派；fail-open 明确：字段在即放行，钩子自身崩→降 warn 不拦 | §2 C4 正锚 |
| **档位** | **block**（4/4）。缺 typed 申报→机械拒收该任务单（fail-closed on missing declaration；fail-open on hook error） | |

### (c) 词元未知/手误（token unknown/misspelled）→ **warn**

| 判据 | 评估行 | 锚 |
|---|---|---|
| C1 | 立——改字面重发，幂等 | §2 C1 |
| C2 | **不立**——错词失效面＝单调用 rc 级报错，即发即显（fail-loud 已内建：未知字段 rc9；词表 rc9 两发＝严格性实弹，手误 18→27 补正行并录禁改史）；无静默假绿通道，防的是手误不是假绿 | mu-gap:22/:44 |
| C3 | **不立**——补正行可数，但静态词表钩子的误拦源＝合法新词元不在表（词表 18→27 增长实录＝表外合法词元结构性存在），误拦率不可证 < 阈值 | mu-gap:44 |
| C4 | 立——单调用失败面有界 | §2 C4 |
| **档位** | **warn**（2/4）。降级动作：未知词元→WARN 行＋下游 rc9 照走（不新增拦截层） | |

### (d) 越类通道无印（escalation-class channels without human stamp）→ **warn**

| 判据 | 评估行 | 锚 |
|---|---|---|
| C1 | 立——被拦的是无印发射，补印后重放幂等 | §2 C1 |
| C2 | **不立**（主判）——所防失效主族＝越权/不可逆外发（授权家族），仅当载荷为自证闭合申报时间接属假绿第三形态；族归属按主族判，禁以偶发载荷扩族（C2 窄义铁律）。真正假绿家族的自证申报已在 (b)/(e) 两点被拦 | §2 C2 |
| C3 | **不立**（硬判）——升级阀＝法定无印必经道（同目标两轮失败→升级派工方）；席→派工方通道按现行法即无印合法常态道。无差别无印即拦＝结构性误拦法定升级阀，误拦率可预证非低 | cw-hpj §五升级阀；cw-ci-sop §R R5 |
| C4 | **不立**（边缘）——升级通道被钩子自身失效卡死＝阻塞疏导域生命线（修复轮帽 3 的逃生门） | cw-hpj §五 |
| **档位** | **warn**（1/4）。降级动作：无印越类通道发射→WARN 行（通道＋载荷类回显）。真属 block 档子类＝不可逆写操作面（推保护分支/runner 重启/在用运行体迁移——L11/L12 判例族），在本 ask 五点之外，登记「候立新钩点票」不越权并入本点 | cw-ci-sop L11/L12 |
| **并录行（候他席异判）** | 若他席把本点收窄为「自证闭合载荷的无印外发」则 C2 立；C3 仍须出示台账实证证明窄义口径误拦率 < 阈值。两行并录后按 §2 优先级序（C2>C3）机械合并：其 C3 行有实证则窄义 block、宽义 warn 并存 | 预定义序 §2 |

### (e) PRM 零容忍 seed 命中（zero-tolerance seed hit）→ **block**

| 判据 | 评估行 | 锚 |
|---|---|---|
| C1 | 立——拒受理可逆：轮次迭代实录（行1 not-admitted→行2 结构修复 false_green 2→0）；补正行追加式并录禁改史 | ledger:1-2；mu-gap:44 |
| C2 | **立**（字面）——PRM 律零容忍＝假绿家族本尊：行1 false_green=2→not-admitted（L2 裁定）；行20 PUSH21 fc_score_false_green=1 且 push_landed=0＝seed 命中即拦发射现役实录；ZB22 零容忍拒 MATCH | ledger:1/:20；mu-gap:44 |
| C3 | **立**——台账即标定数据本体：false_cut 全零（0/13 行）＝误拦实测率 0；false_green 命中行与结构修复一一对应＝检出-修复闭环可计量；阈值可由 false_cut 计数回归钉 | ledger 全量 20 行 |
| C4 | **立**——爆炸半径＝单裁决受理面：PRM 链缺席时业务不阻（fail-loud 未判…不阻；盲评未判实质由电池+审计承载）＝链自身已演示 fail-open 纪律；seed 命中 block 亦为单受理级（不阻业务链，仅拒账） | mu-gap:34/:50 |
| **档位** | **block**（4/4）。零容忍 seed 命中→机械拒该受理/入账行 | |

## §4 档位总表

| 钩点 | C1 | C2 | C3 | C4 | 档位 |
|---|---|---|---|---|---|
| (a) 索引陈旧 | ✔ | ✘ | ✘ | ✘ | **warn** |
| (b) 缺第零步申报 | ✔ | ✔ | ✔ | ✔ | **block** |
| (c) 词元未知/手误 | ✔ | ✘ | ✘ | ✔ | **warn** |
| (d) 越类通道无印 | ✔ | ✘ | ✘ | ✘ | **warn** |
| (e) PRM 零容忍 seed | ✔ | ✔ | ✔ | ✔ | **block** |

计数：block 档 2 点（b/e），warn 档 3 点（a/c/d）。

## §5 不适用登记（诚实边界）

- **脚本纪律**：本轮为纯推导卷（markdown），未铸任何脚本——bak 先行不适用（目标路径原不存在，ls 实证空目录）；selftest/stdlib/零网络/ASCII 件名条款不适用（无代码件面；本卷件名 derivation-hook-strength.md 本身 ASCII）。
- **PRM/MCP 反馈律**：本轮零 MCP/PRM 面调用（全程 Bash grep/ls、Read、Skill 三类本地工具）——反馈行零条，如实登记。
- **判例 ID 缺口**：fc_zb20/fc_zt21 三查零命中（§1），以在卷近亲判例代锚，候主会话补锚。
- **修订协议**：本卷 append-only——后续轮次改判据须旧表存照另铸行，禁原地改史。

——铸毕 20261212·hook-strength derivation seat·输入＝ledger 20 行全量＋mu-gap-verdict-20261210 全文＋cw-heavy-piece-joint v1.0＋cw-ci-sop v2.17——
