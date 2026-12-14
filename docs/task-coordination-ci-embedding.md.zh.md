# 嵌入指南中文原稿存档：任务流嵌入指南——工作流第零步注入法（v1.1·20261213）

> **性质**：中文原稿存档（`.md.zh.md` sibling）。主文件＝`docs/task-coordination-ci-embedding.md`（v1.1·20261213·任务流嵌入指南）；本存档冻结其 v1.0 中文口径，并按「引文必核·样例必跑」纪律附勘误三条（§0）与实跑自验记录（§10）——主文件后续如有修订，以主文件为新版口径。v1.1（20261213）主文件增 PH03 玩具级/GRADE 红判层取用行，本存档已按派发令同席同步同增行（§3 表增行＋细则增行）；其余 v1.0 冻结面不追改。
> **owner**：PRM-CI 升级实现席 10（与主文件同席所有）。上游四面均已落岸且本会话一一实读：知识正典（`docs/ci-knowledge/ci-knowledge.json`，schema `rocqwash-ci-knowledge/1`）／查询面（`tools/prm_ci_knowledge.py`，schema `rocqwash-ci-knowledge-query/1`）／gate 桥（`docs/ci-gate-crosswalk.json`，schema `rocqwash-ci-gate-crosswalk/1`）／锚账（`docs/ci-knowledge/anchor-ledger.jsonl`）。
> **现役基线锚**：新全绿正典 head `0914145`〔run 49064485420·attempt1 连续走完全航道·1396 模块 COQCHK_ALL_PASS·gate2 CLEAN·gate7 19/19 clean·gate4 FAIL=0〕（源：D:/CI/CI_Set.md L1；十二炉谱全账见同文件 L108 与 D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md）。

## 0. 存档页：勘误三条（相对主文件 v1.0·均已实跑/实读取证）

1. **勘误一（相位轴语义）**：主文件 §3 的 PH00-PH05 语义表系知识卡落盘前的推定稿。落岸冻结词表以两处为准——查询面 `PHASES` 冻结 PH00-PH05（`tools/prm_ci_knowledge.py` L143；`--phase PH9` 即 argparse rc2 实证）＋正典 `vocab.phases` 冻结 PH01-PH04 与 `phase_meanings`（`docs/ci-knowledge/ci-knowledge.json`）。冻结语义：PH00＝工作流第零步注入·PH01＝推岸前预检与落岸整合面·PH02＝本地修绿循环面·PH03＝CI 认证航道面·PH04＝收官绿判与基线面·PH05＝保留（查询面设计注 L115-119 原文见 §3 引文）；正典现占 PH01-PH04（占位统计 §3 表），PH00/PH05 未占——查询 rc0 零命中＝数据。主文件样例①②⑧按推定相位实跑为零命中（§4 逐条回填实证），本存档按冻结词表重排。
2. **勘误二（病型行数口径）**：主文件「QEQ 16 病型表」沿契约旧口径。CI_Set.md L101 定谳「病型→修法对照·14 病型行〔20261213 本机逐行核实证·`grep -c '^| '`=15 含表头即 14 数据行；旧口径 16 废〕」——本会话同命令实测仍为 15（§10）。正典卡 `counts.pathology=16` 的账目口径＝QEQ 卡 14 表行＋wave-2 二行入型（ISO 破折＝CI-K-P13·异代 .vo＝CI-K-P14），两口径并存不冲突。
3. **勘误三（crosswalk 落点名）**：主文件 owner 行引「docs/ci-gate-crosswalk-v2.md」；落盘正形＝`docs/ci-gate-crosswalk.json`（schema `rocqwash-ci-gate-crosswalk/1`·七 gate 行＋id_registry 13 项·本会话实读）。

## 1. 第零步注入法（为什么与三行正形）

CI 判例的暴露点几乎全在闸上（gate1 毒词／gate4 词面屏／DEP-PRECHECK 依赖预检／gate7 提取面／gate2 摘要面），而判例的正形约束早已在册——不查就用＝把白烧过的炉再烧一遍（炉谱实证：十二炉 48748313199→49064485420，全账见 D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md 七炉号账与 wave-2 八至十二炉；D:/CI/CI_Set.md L108 十二炉全谱行）。因此定立工作流第零步：

1. **报症候**：拿当前红面/任务面最扎眼的词面当 `--symptom`（真实报错原文、禁忌词、卡名词——见 §4 十样例）。
2. **报相位**：按 §3 冻结词表选 `--phase PH0x`；已知闸号加 `--gate gateN` 收窄（gate 轴含主闸与 crosswalk 桥两侧）。
3. **注入执行**：命中条目按其 kind 域执行——`fix`（病型→修法）／`gate`（判例律）／`constraint`（禁忌约束）／`technique`（校准正典）；**命中为零也是数据**（rc0，见 §5）——如实记「无在册判例」后放宽词面重查，禁编造条目充数。

第零步只注入不裁决：查询面给的是在册正形与反例，工作流席仍按自己的任务书判定适用性；注入动作本身不改树、不碰闸脚本。

## 2. 取用入口 CLI 正形（冻结契约面·本会话实跑验证）

```text
python -I tools/prm_ci_knowledge.py --symptom <文本> [--phase PH00-PH05] [--gate gateN] [--id CI-K-*] [--limit N] [--out P] [--knowledge FILE] | --selftest
```

- `--symptom` 与 `--selftest` 为**强制契约面**：二者缺一即 argparse 拒收（rc2）——实跑报错原文「`--symptom is required unless --selftest`」；同给二者时 `--selftest` 优先（CLI L20-21·L661-662）。
- 输出为 JSON 行，每行必带 schema 戳 `rocqwash-ci-knowledge-query/1`；payload 十键定序 `schema,id,kind,symptom,fix,gate,phase,crosswalk,anchors,source`（CLI render L305-318）；条目本体 schema 为 `rocqwash-ci-knowledge/1`（词表归知识卡）。
- kind 冻结映射：`pathology→fix·precedents→gate·taboos→constraint·calibration_canon→technique`（CLI L137-142）。
- 轴词表冻结：相位 `PH00…PH05`（CLI L143）·闸轴 `DEP-PRECHECK,BUILD,S1,gate1…gate7,CERT`（CLI L144-145）·id 前缀 `CI-K-`（L147）。
- `--id CI-K-*` 直取卡行：id 词表归知识卡与 crosswalk 所有——正典 42 条 id 全表实读在册（§3 占位列）；crosswalk `id_registry` 13 项桥表可溯源到炉号/commit/卡行。本指南不代铸任何具体 id。
- `--knowledge FILE` 显式换库；默认知识库路径 `docs/ci-knowledge/ci-knowledge.json`（CLI L134）。
- 匹配律：症候词按空白切词、子串级命中、至少一词命中方入榜；排序＝命中词数降序→id 升序——全序保证同字节输出稳定（CLI L48-53·L283-302）。
- 运行位：rocqwash 仓根（`cd D:/ComplexAnalysis/rocqwash`）＋ `python -I` 隔离模式；stdlib only·零网络·零子进程（CLI L55）。
- 本轮查询面只经 **CLI 直调**——skill_query 注册通道未开（mcp roster 78 不动），工作流席勿等待不存在的 MCP 工具名。

## 3. 相位轴 PH00-PH05 冻结词表与取用映射（按落岸正典重排）

冻结语义引文（查询面设计注，`tools/prm_ci_knowledge.py` L115-119 原文）：「PH00 workflow step-zero injection, PH01 pre-push/pre-landing supply, PH02 compile-loop pathology, PH03 gate audit, PH04 certification close and reflow, PH05 reserved. The canon currently occupies PH01-PH04; the face freezes the wider axis the contract names, and an unoccupied phase answers zero - data, not error.」

正典冻结中文语义（`docs/ci-knowledge/ci-knowledge.json` `vocab.phase_meanings` 逐字）：PH01「推岸前预检与落岸整合面（闭包走查·落岸四步·软复位整合·verbatim 移植）」·PH02「本地修绿循环面（洋葱剥离·编译→读日志→只修当前一个错→再编译）」·PH03「CI 认证航道面（DEP-PRECHECK·BUILD·gate1-7）」·PH04「收官绿判与基线面（绿判三要素·verdict 判读·基线换代·判例回灌）」。

| 相位 | 冻结语义 | 正典占位（本会话实算·共 42 条） | 典型真实症候词 | 第零步注入什么 |
|---|---|---|---|---|
| PH00 | 工作流第零步注入（本指南本身） | 0 条（未占） | 任务面无红·仅「开工」 | 本指南＋全域 `--limit` 收窄清单 |
| PH01 | 推岸前预检与落岸整合面 | 9 条：CI-K-T24/T22/C03/C04/C05/W01/W06/W07/P15 | 推岸批量新件／`module-not-found`／四闸预跑 | 禁忌 24 闭包走查·四闸预跑·落岸四步·软复位整合·verbatim 移植 |
| PH02 | 本地修绿循环面 | 16 条：CI-K-P01…P12/P16/J04/W09/T23 | `Found no subterm matching`／`UNDEFINED EVARS`／`Cannot find witness`／`order entry … missing` | 病型→修法对照（14 行表）·洋葱剥离律·退役双册同步 |
| PH03 | CI 认证航道面 | 13 条：CI-K-P13/P14/J01/J02/J03/W02/W03/W05/W08/T20/T21/C01/C02 | `Lra`／ISO 日期戳 FAIL／`Obj.magic`／gate2 `DIRTY`·Axioms 点名 | 五关判例处方·std-surface 校准·gate7 长帽重读·取消令 |
| PH03（玩具级/GRADE 红判层·v1.1 同步增行） | CI 认证航道面——证明分级审计（波内预演闸） | 0 条（白皮书 v1.0 新铸层·canon 未占） | GRADE 注释缺失／GRADE 标 `T` 而 tactic 全 `reflexivity`/`lia`（伪 T 级 false_green）／`Proof. intros. reflexivity. Qed.`／`intros. lia. Qed.`／proof body 零 Definitions 消费／自引用循环 | 取用走白皮书指针（跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md §二-§三·§七）：TG3 reflexivity 玩具标 C 禁计 T·TG4 lia-only 标 M 禁计 T·TG5 零消费＝TOY 红·TG6 循环＝红·TG7 GRADE 缺失/错标＝红（零容忍）·C/M 不计非平凡 KPI——此层症候查询 rc0 零命中＝数据·MCP 候选 proof_grade_audit／toy_proof_scan 未注册勿等 |
| PH03（ext 源外部权威锚层·v1.2 同步增行） | CI 认证航道面——外部权威锚融合层（全 `gate=CERT`·`0914145`/run `49064485420`） | 25 条（20261214 ext 融合）：`CI-K-J07..J11/J14/J15`＋`CI-K-C07..C24` | `Salikhov` Poincaré 根限·Jury 整数闭合／`Niven` 四槽 Set 载装配／`Banach` 非交换尾界 `esp_diff_le_tail`／`Stoneham` 移位恒等／`piu_mu` `Hesc` 消解／`Pinsker` `p2_c`／`Chudnovsky` 二分合并／`EquidistModulus`／Zeilberger–Zudilin 笼界 `ρ=(3/20)^n` | 注入外部权威定理原源、反例禁界与 Set 构造对照表（`ext:{url,quote}` 锚落 `anchors.refs` 与 `anchor-ledger.jsonl`·route E 族 E01/E02/E04/E06/E07/E10/E12/E13/E15）；计算核/编译侧姐妹 26 条（含 `map-nth` `P17-P20`·`T25-T26`·`W11-W27`）跨查 `--phase PH02`/`--phase PH01` |
| PH04 | 收官绿判与基线面 | 4 条：CI-K-J05/W04/W10/C06 | verdict 判读／假绿／「役毕」／基线换代 | 绿判三要素·陈旧 json 三验·软复位线性链·PRM 回灌 |
| PH04（ext 源边界锚与证书层·v1.2 同步增行） | 收官绿判与基线面——外部权威边界锚与数据面证书（全 `gate=CERT`·`0914145`/run `49064485420`） | 5 条（20261214 ext 融合）：`CI-K-J06/J12/J13`＋`CI-K-T27/T28` | `Bugeaud` 三族数字结构禁止与 **Bailey 2012** 边界锚／`μ(π)≤2` 保守已证锚（ZZ `μ(π)≤7.103`·`α=8`）／`Machin-like` 交错尾界与 `BBP-spigot` 双路径逐块余量对齐证书（`pi_hex_1g_v2`） | 注入收官声明诚实边界（route E 族 E03/E08/E11）：禁将未证猜想（π 正规性/`μ(π)≤2`）冒充已证定理，须锚定 Bailey 2012 实证边界或 ZZ 保守上界，并以双路径余量＋64 位素数模校验认证数据面 |
| PH05 | 保留（canon 未占） | 0 条 | — | 查询 rc0 零命中＝数据 |

gate 名取自 CI_Set.md 关卡行正典：gate1-7＝「毒闸/注释闸/语句普查/提取执行/vo 检疫/公理哨/coqchk」（D:/CI/CI_Set.md L40）。闸轴未铸位如实登记：正典 `gates_unfilled=["gate3","gate5"]` 且 `gates_unfilled_note` 明言「未铸待补·不许编造」——查 gate3/gate5 得零命中是诚实答案（CLI selftest V3 unfilled gate3 zero 实证）。

### 各相位取用细则

- **PH01 推岸前预检与落岸整合**：禁忌 24 原文「凡供给/移植/跨会话批量推岸（新件带依赖闭包落位），推前必须在本地模拟 CI 的 DEP-PRECHECK——**coqdep 递归闭包走查零缺才准推**」（SKILL.md L290·引文含原文粗体标记）；走查递归到底——「实测 carriers 链 7 层深仍须展开到底」「全闭包 19 件落岸方放行」（DEPPRECHECK 卡 L44）；源优先序 Main 仓 Live＞落岸准备区＞zt 回传沙箱（同卡 L44）。落岸四步 verbatim→拓扑插册 R 锚→coprj→自底向上炉验（同卡 L46）·侧车随绿随落（L47）·软复位整合流（SKILL.md L447）。实跑命中：样例③⑧（§4）。
- **PH02 本地修绿循环**：Qeq 系改写病根＝「stdlib `Qeq x y` delta 展开为 `(Qnum x * QDen y = Qnum y * QDen x)%Z`」「plain `rewrite H`（H : Qeq x y）按该 Z 子式搜索目标，任何 Q 层目标必空」（QEQ 卡 L8-9）；修法＝setoid_rewrite 或 unfold 后纯 Z 层 lia/exact（病型表首行 L16＝CI-K-P01）。病型→修法对照 14 行全表（QEQ 卡 L16-29·CI_Set.md L101 口径）；QleS 载体屏障＝「无 relation 实例可合成（UNDEFINED EVARS |- crelation Q）」须先展开 Qle 走纯 Qle 层（L26＝CI-K-P11）。洋葱剥离循环＝每轮「编译→读日志→只修当前报错这一个错→再编译」，同族病 grep 全文件一次修净（QEQ 卡 L51-56）。退役双册同步律＝「模块退役（归档/删除 .v）必须同提交删 order.txt 行＋_CoqProject 裸基名行」（SKILL.md L441·§6·H 条 4＝禁忌 23 处方全文＝CI-K-J04/T23）。实跑命中：样例②⑤（§4）。
- **PH03 CI 认证航道面**：gate1 毒词律「`Lra` 拖经典实数层进构造性 Set 树＝毒词，`Lqa` 方是 Q 层 `lra` 正源；零 `lra` 调用的文件也不豁免（import 词面即入屏）」（SKILL.md L438＝CI-K-J01）；gate7 四病型族＋重闭包件「显式 `--timeout 900` 重读」（FINALCERT 卡 L58＝CI-K-J03/W08）；gate2 std-surface 校准＝裸名/点名结构性可分·点名豁免＋三靶锚硬计＋裸名硬计（CI_Set.md L43 现役注二＝CI-K-C01/C02/J02）；ISO 破折日期戳「.v 词面日期一律规范八位形 20261213」（SKILL.md L445＝CI-K-P13/W03）；异代 .vo 律「`makes inconsistent assumptions`＝异代铁证·唯一解＝从 .v 对本树重编」（DEPPRECHECK 卡 L45＝CI-K-P14/W02）；取消在飞节约令（CI-K-W05）。实跑命中：样例①④⑥⑦（§4）。
- **PH03 玩具级/GRADE 红判层（v1.1 同步增行·20261213）**：编译绿≠合规——玩具级证明与 GRADE 失守在本层判红。正形锚＝白皮书《证明体分级审计与玩具级防线》v1.0（D:/ComplexAnalysis/attn/跨线资产/分析与工单/）：§二 C/M/T 分级（C＝vm_compute/reflexivity 证书面·M＝lia/Lqa/omega 算术面——均不计非平凡 KPI·唯 T＝结构推理计 KPI）＋§三 玩具七闸 TG3 reflexivity 玩具（`Proof. intros. reflexivity. Qed.`·命中标 C 禁计 T）／TG4 lia-only（命中标 M 禁计 T）／TG5 工程价值（Definitions 消费计数·0 消费＝TOY 红）／TG6 自引用循环＝红／TG7 GRADE 标注（缺失＝红·错标＝红）＋§七 零容忍律七「伪 T 级＝false_green·机械拒绝」。闸号消歧：gate1-7＝CI 真闸（毒闸/注释闸/语句普查/提取执行/vo 检疫/公理哨/coqchk·CI_Set.md L40）·TG1-TG7＝波内预演闸（TG 前缀禁与真闸混写）。MCP 候选工具 proof_grade_audit／toy_proof_scan＝白皮书 §六 候选·roster 未注册勿等。本层 canon 未占——第零步查询得零命中（rc0）＝数据，取用按白皮书指针注入。
- **PH03 ext 源外部权威锚层（v1.2 同步增行·20261214）**：`docs/ci-knowledge/ci-knowledge.json` 融合 `ci-knowledge-ext.json` 56 条外部权威锚后（总计 103 条＝core 42＋白皮书 T01-T05 5 条＋ext 56 条），PH03 新增 **25 条**（全部 `gate=CERT`·一手锚 `0914145` / run `49064485420`·`ext:{url,quote}` 落 `anchors.refs` 与 `anchor-ledger.jsonl`）：①`precedents` 7 条——Banach 非交换指数尾界 `esp_diff_le_tail`/Cauchy/`bpa_binom`（`CI-K-J07..J09`·Mathlib4＋MSE 3625270 反例边界）、Niven 路线 π 无理性 Set 载四槽装配（`CI-K-J10/J11`·对照 Mathlib4 Cartwright）、Chudnovsky 交叉 GCD 约去规范化（`CI-K-J14`·SO33618522）、Stoneham `α_{2,3}` BBP 移位恒等式轨道机械与基-2 正规性等分布桥（`CI-K-J15`·Bailey–Crandall 2002 Theorem 3.2/4.8）；②`calibration_canon` 18 条——Salikhov 三阶递推 Poincaré 根限与 Jury 整数闭合（`CI-K-C07..C09/C11`）、`piu_mu` 逃逸前提 `Hesc` 量化消解（`CI-K-C10/C12`）、`μ(π)≤2` 幂预算渲染链（`CI-K-C13/C14`）、两点 Pinsker `p2_c` Bishop 界/Canonne KL-TV 界谱/Boltzmann 收缩（`CI-K-C15..C17/C19`）、Machin-like 交错尾界（`CI-K-C18`）、Zeilberger–Zudilin 笼界 `ρ=(3/20)^n` 与 `artanh` 尾界（`CI-K-C20/C21/C23/C24`）、`C0_EquidistNormal` 星偏差代理桥（`CI-K-C22`）。跨相位联动：编译与构造侧姐妹条目共 26 条分落 `PH02`（9 条 `BUILD`：`map-nth` 单步 `vm_compute`/ring/Qeq `CI-K-P17..P20`·Champernowne `P21`·Lambert Padé `P22..P23`·Banach/piu_mu 禁界 `T25..T26`）与 `PH01`（17 条 `BUILD`：`CI-K-W11..W27`），认证席触及计算核或构造细节时跨查对应相位或 `docs/route-ci-extension-v1.md` §3.6 E 族行。查询面现状注记（20261214 实跑）：56 条 ext 源条目全过 `ci_knowledge_validate.py`（103 条 `red=0 ok=true`）与 `prm_ci_knowledge._validate_entry`（0/56 失败），惟正典中既有白皮书项 `CI-K-T04/T05` 使用多值 `phases` 列表使当前 CLI 实调返 `rc=9` fail-loud（§6 纪律），待单值 `phase` 对齐后 CLI 直调即命中，对齐前直读正典 id 或 route §3.6。
- **PH04 收官绿判与基线面**：绿判三要素「run 号＋conclusion＋COQCHK_ALL_PASS 三要素齐方判绿（run conclusion 不可单凭轻信）；红判先分内容红/尾部红再落刀」（FINALCERT 卡 L36＝CI-K-J05/C06）；陈旧 json 假绿三验「①全新 json 路径（轮次/时戳命名·禁固定路径复用）②EXIT 真取（无管道）③EXIT 与 verdict 字段双验咬合——缺一禁判绿」（SKILL.md L446＝CI-K-W04）；软复位整合流「并行会话已推岸后本地整合标准式＝`git reset --soft origin/main`→重 stage 净增量→线性提交；禁 merge/rebase 拉叉·禁硬复位弃劳动」（SKILL.md L447＝CI-K-W06/C05）；役毕回灌判例⑩「役毕判例以 PRM 嵌入工作流回灌技术文档（pack→盲判→route→score→ledger 全链·rocqwash CLI 面）」（FINALCERT 卡 L60＝CI-K-W10）。
- **PH04 ext 源边界锚与证书层（v1.2 同步增行·20261214）**：融合正典在 PH04 新增 **5 条**（全部 `gate=CERT`·一手锚 `0914145` / run `49064485420`）：①`CI-K-J06`——Bugeaud 式有限测度数字结构禁止定理（长常值游程/截断有理窗/周期块重复三族统一 `hit-versus-size`），对 π 正规性未证面以 **Bailey et al. 2012** 实证正典为边界锚（PH01 姐妹 `CI-K-W11/W12`）；②`CI-K-J12/J13`——Machin-like `arctan` 交错尾界与 BBP-spigot 双路径逐块无歧义余量对齐证书（Bellard `pipcrecord.pdf §3` 模板、`pi_hex_1g_v2` 10⁹ hex 数据面＋64 位素数模校验，PH03 姐妹 `CI-K-C18`）；③`CI-K-T27/T28`——`μ(π)≤2` 声明的搜索预算禁界，严分「未证猜想/非有效充分大 q」与「已证保守锚 Zeilberger–Zudilin `μ(π)≤7.103205334137...`/`α=8` 整数预算槽」及 MathWorld eq.(1)/(4) 双向等价边界（PH03 姐妹 `CI-K-C13/C14`）。收官席出绿判/论文声明/数据面证书前须核此 5 条，严防边界声明越界。

## 4. 第零步调用样例（真实症候词·本会话逐条实跑回填）

以下症候词全部取自三卡与 SOP 的真实报错原文（行号见 §9 SOURCES）；每条右侧记录本会话实跑 rc 与命中 id（运行位 rocqwash 仓根＋`python -I`）。**主文件样例①②⑧按推定相位（PH02/PH01/PH04）实跑为零命中——勘误一实证；本存档已按冻结词表改挂正形相位。**

```text
# ① 异代 .vo 假红（PH03·DEPPRECHECK 卡判例②；正典 CI-K-P14/W02 挂 PH03）
python -I tools/prm_ci_knowledge.py --symptom "makes inconsistent assumptions" --phase PH03 --limit 5
#    实跑：rc0·命中 CI-K-P14(fix)+CI-K-W02(gate)——注入「从 .v 对本树重编·禁外来 .vo 混本树缓存」

# ② Qeq 改写空咬（PH02·QEQ 卡病根族；正典病型族挂 PH02）
python -I tools/prm_ci_knowledge.py --symptom "Found no subterm matching" --phase PH02 --limit 5
#    实跑：rc0·命中 CI-K-P01/W09/P10/P16——注入「plain rewrite 咬 Qeq＝搜 Z 子式必空——改 setoid_rewrite 或 unfold 后 Z 层收口」

# ③ 推岸批量新件（PH01·禁忌 24）
python -I tools/prm_ci_knowledge.py --symptom "推岸 批量 新件 依赖闭包" --phase PH01 --limit 5
#    实跑：rc0·命中 CI-K-T24/T22/C05/W01/W06——注入「推前本地 DEP-PRECHECK 模拟·闭包走查零缺才准推」

# ④ gate1 毒词（PH03·收官役炉①）
python -I tools/prm_ci_knowledge.py --symptom "Lra 毒词 import" --gate gate1 --phase PH03 --limit 5
#    实跑：rc0·命中 CI-K-J01——注入「Lra≠Lqa 一字差——import 词面即入屏·零 lra 调用文件不豁免」

# ⑤ 退役残行（PH02·收官役炉③·禁忌 23）
python -I tools/prm_ci_knowledge.py --symptom "order entry missing 退役" --phase PH02 --limit 5
#    实跑：rc0·命中 CI-K-J04/T23/P08——注入「退役双册同步律——order.txt 行＋_CoqProject 裸基名行同提交删」

# ⑥ gate7 提取面 born-clean（PH03·四病型族）
python -I tools/prm_ci_knowledge.py --symptom "Obj.magic born-clean 提取" --gate gate7 --phase PH03 --limit 5
#    实跑：rc0·命中 CI-K-J03——注入「四病型族处方＋重闭包件 --timeout 900 显式长帽重读」

# ⑦ gate2 摘要面 DIRTY（PH03·std-surface 校准）
python -I tools/prm_ci_knowledge.py --symptom "gate2 DIRTY Axioms 点名" --gate gate2 --phase PH03 --limit 5
#    实跑：rc0·命中 CI-K-C02/J02/C01——注入「裸名/点名结构性可分——点名豁免＋三靶锚硬计＋裸名硬计」

# ⑧ 推岸前最后一查（PH01·三问嵌入；正典落岸四步/五律挂 PH01）
python -I tools/prm_ci_knowledge.py --symptom "推岸前三问 落岸四步" --phase PH01 --limit 5
#    实跑：rc0·命中 CI-K-C03/C04——注入「§7 三问全文＋落岸四步对账单」

# ⑨ 查询面自检（开工先验·不占炉）
python -I tools/prm_ci_knowledge.py --selftest
#    实跑：stdout「prm_ci_knowledge selftest: PASS」·rc0

# ⑩ 零命中也是数据（rc0）——词面过窄时放宽重查
python -I tools/prm_ci_knowledge.py --symptom "某个过窄的自造词" --phase PH01
#    实跑：rc0·0 行＝数据「无在册判例」——放宽词面或换相位轴重查，禁编造
```

落盘形：需要留档时加 `--out P`；命中时 stdout 与 out 文件字节恒等、零命中时 out 落 0 字节文件（本会话实跑：零命中样例 out=`wc -c`=0·rc0）；rc9 时查询面**不写 --out**（§6）。

## 5. rc 判读表（0 数据／2 usage／9 知识面红）

rc 语义与现役四旧面同族（同构锚实测：`tools/prm_route.py` L35「0 routed (a route is data, never an error)」；`tools/prm_score.py` L261「no score written (fail loud)」；`tools/prm_ledger.py` L31-33 rc 族含「1 selftest red」）。

| rc | 面 | 语义（查询面 Exit-codes 原文语义） | 工作流席动作 |
|---|---|---|---|
| 0 | 数据面 | 查询成立，命中条目随 JSON 行返回；**命中为零也是数据**，不是错（CLI L74「0 query answered (zero hits is data, never an error)」） | 有条目按 kind 域执行；零命中记「无在册判例」并放宽重查 |
| 2 | usage | 调用形错（缺 `--symptom`/`--selftest`、非法 `--phase`/`--gate` choices、负 `--limit` 等 argparse 拒收；本会话双证 rc2） | 修正命令行重调；不产生任何输出文件 |
| 9 | 知识面红 | 知识库文件不可读／记录坏／词表非法——fail-loud：stderr 逐 offender 点名且**不写 `--out`**（CLI L74-77） | 停注入·按 §6 失败语义上报；禁降级裸奔开工 |

验证面备注：配套验证器（rocqwash-ci-knowledge 验证族）另有 `rc1＝selftest red`（同构 prm_ledger.py rc 族「1 selftest red」）；查询面自身无 rc1（本会话实跑 rc 仅见 0/2/9）。

## 6. 失败语义：知识面红≠工作流红·fail-loud 上报

1. **知识面红≠工作流红**：rc9 只判定知识面自身坏（`--knowledge` 文件不可读、记录结构坏、冻结词表非法），它**不是**对工作流任务的红判——但第零步被红＝注入失败，任务失去在册约束护网。
2. **禁降级裸奔**：注入失败后「跳过取用直接开工」是被禁动作——未注入即动手＝把白烧过的炉再烧一遍（§1 十二炉谱）。
3. **fail-loud 上报三正形**（同构 prm_score.py rc9 纪律：stderr 点名且不写 --out；查询面实跑报错原文「knowledge unreadable: …／no output written (fail loud)」，坏记录时 stderr 前缀 `KNOWLEDGE-RED:` 逐条点名——CLI L329-333）：①保留 stderr 点名原文（文件＋记录位）不转述不吞；②确认无半截 `--out` 产物残留（查询面契约保证·本会话实跑 rc9 后 out 路径不存在）；③把点名上报障面/任务书（escalate 或登记），知识面修复后**重跑第零步**再开工。
4. **零命中不是红**：rc0 命中 0 条如实记「无在册判例」，放宽词面／换轴（symptom→phase→gate）重查；若工作流席确认该症候属新病型，走 §3 PH04 回灌链铸卡——「判例必须带一手锚（炉号/commit/裁决号）」（FINALCERT 卡 L60）。

## 7. 推岸前三问嵌入（DEPPRECHECK 卡 How-to-apply）

任何工作流席进入「准备推岸/落岸/交批」时刻（冻结词表 PH01），第零步注入必须包含三问且**三问全过才准推**。DEPPRECHECK 卡 How-to-apply 原文（D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md L49）：

> 推岸前三问全过才准推——①闭包走查零缺？（递归到底·源优先序取正）②新件全部从 .v 本树重编？（无外来 .vo 混入）③落岸四步齐＋侧车随绿随落？（插册/coprj/炉验/侧车四面对账）·在飞炉若走查判注定红→即断节约（判例⑤）

嵌入正形（工作流席操作序）：

1. 第零步先查：`--symptom "推岸前三问 落岸四步" --phase PH01`（样例⑧·实跑命中 CI-K-C03/C04）。
2. 逐问对账：①闭包走查零缺（递归到底·禁一层截断·「实测 carriers 链 7 层深仍须展开到底·全闭包 19 件落岸方放行」·DEPPRECHECK 卡 L44）②新件全从 .v 本树重编（异代 .vo 律·同卡 L45）③落岸四步齐——verbatim 落位／order.txt 拓扑位插入＋R 锚行／_CoqProject 裸基名行同提交登记／自底向上炉验，侧车随绿随落（对账词面据 DEPPRECHECK 卡 L46-47）。
3. 任一问不过＝禁 push；在飞炉若走查判注定红→即断节约（判例⑤·runner 腾窗·CI-K-W05）。
4. 推岸整合走软复位线性链：「并行会话已推岸后本地整合标准式＝`git reset --soft origin/main`→重 stage 净增量→线性提交」（SKILL.md L447）；禁 merge/rebase 拉叉、禁硬复位弃劳动。

## 8. 工作流席嵌入检查单（五条）

1. 开工第一条命令＝第零步查询（CLI 直调·`python -I`·rocqwash 仓根）；开工先验可加 `--selftest`（样例⑨·PASS 方用）。
2. 症候词用报错原文/卡名词，不自造近义改写（§4 十样例的词全部真实在卷且已实跑）；匹配是子串级按空白切词——多字中文连写算一个词，必要时以空格分词（§2 匹配律）。
3. rc 判读按 §5：0 消费／2 改命令／9 停手上报（§6）；零命中放宽重查禁编造。
4. id 直取（`--id CI-K-*`）取真实 id——正典 42 条 id 或 crosswalk `id_registry` 13 项桥表在册（实跑样例：`--symptom "三要素" --id CI-K-C06` 命中 PH04/CERT 一条）；不代铸。
5. 推岸时刻 §7 三问强制（冻结词表 PH01）；判绿时刻守三验/三要素（PH04 锚）；gate3/gate5 未铸位零命中是诚实答案，勿当红。

## 9. SOURCES 域（只读引用·不入典拷贝）与版本兼容

知识源只读引用，条目本体归知识正典落盘（`docs/ci-knowledge/ci-knowledge.json`），本指南不拷贝正文进任何数据面：

| 源 | 贡献域 |
|---|---|
| docs/ci-knowledge/ci-knowledge.json | 正典数据面（schema `rocqwash-ci-knowledge/1`·42 条·vocab 冻结词表·占位统计）——§3 表与 §4 命中 id 的数据源 |
| docs/ci-knowledge/anchor-ledger.jsonl | 锚账（28 项一手锚·炉号×commit×卡行）——任何 id 可溯源 |
| docs/ci-gate-crosswalk.json | gate→id 桥（schema `rocqwash-ci-gate-crosswalk/1`·七 gate 行·id_registry 13 项）——§8 第 4 条 id 直取链 |
| tools/prm_ci_knowledge.py | CLI 冻结契约面——§2/§3/§4/§5/§6 的实现正形（本会话实跑验证） |
| D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md | §3 PH01/PH03·§7 三问全文（L49）·闭包走查正形（L44）·异代 .vo 律（L45）·落岸四步（L46-47） |
| D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md | §3 PH02·§4 样例②（病根族 L8-9·病型对照 14 行表 L16-29·QleS 屏障 L26） |
| D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md | 十二炉谱（七炉号账 L19-29·wave-2 八至十二炉 L40-48）·五关判例（L31-36）·gate7 长帽（L58）·判例⑩ PRM 范式（L60） |
| C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md | §4 禁忌 23/24（L289-290）·§6·H 判例 1-8（L438·L441·L445-447） |
| D:/CI/CI_Set.md | 基线锚（L1）·gate1-7 关卡正典名（L40）·现役注二（L43）·病型行数口径（L101）·十二炉全谱（L108） |
| D:/必读数据/构造性约束.txt | #4「NO Prop leakage：statement faces carried by Set/Type; zero new statement-level Prop declarations」（L19）——Set 树约束面总纲，嵌入判例时的语句面红线 |
| tools/prm_route.py·prm_score.py·prm_ledger.py | §5 rc 判读同构锚（L35／L261／L31-33·本会话 grep 实测） |
| docs/ci-knowledge/ci-knowledge-ext.json | 外部权威锚 56 条融合正源（20261214 并入 `ci-knowledge.json` 使总计 42→103 条：`P17-P23`/`J06-J15`+`W11-W27`/`T25-T28`/`C07-C24`；PH03 25 条＋PH04 5 条＋PH01/PH02 26 条·URL 锚链同步 `anchor-ledger.jsonl`） |

- **版本兼容**：本文件为新增文档，不触碰四旧面（pack/score/route/ledger）源码、mcp_server.py（roster 78 不动）、run_tests.sh、route-table-v2 frozen head；CHANGELOG 由变更账席位统一收口。
- **存档位**：本稿＝`docs/task-coordination-ci-embedding.md.zh.md`（同席 sibling）；主文件后续修订时以主文件为准，勘误三条（§0）与实跑记录（§10）作为 v1.0 时点证据保留。
- **修订谱（lineage）**：v1.0（20261213）冻结首版（勘误三条＋§10 实跑记录）。v1.1（20261213）派发令同席同步＝PH03 玩具级/GRADE 红判层取用增行（§3 表增行＋细则增行·与主文件 v1.1 增行对齐）——锚源＝白皮书 v1.0（D:/ComplexAnalysis/attn/跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md）；其余 v1.0 冻结面不追改。
- **修订谱续（v1.2·20261214）**：additive-only 同步追补＝§3 PH03 增「ext 源外部权威锚层」（25 条·`CI-K-J07..J11/J14/J15`＋`CI-K-C07..C24`）、PH04 增「ext 源边界锚与证书层」（5 条·`CI-K-J06/J12/J13`＋`CI-K-T27/T28`）两表行＋两细则行＋§9 SOURCES 一行（与主文件 v1.2 同步对齐），附 PH01/PH02 姐妹 26 条跨相位指路及 `prm_ci_knowledge.py` 对 `CI-K-T04/T05` `phases` 报 `rc=9` 现状诚实注；既有一切行列一字不动。

## 10. 自验记录（本会话实跑·20261213·rocqwash 仓根）

| # | 命令 | 结果 |
|---|---|---|
| 1 | `python -I tools/prm_ci_knowledge.py --selftest` | stdout「prm_ci_knowledge selftest: PASS」·rc0（冻结向量组 V0-V7 全过） |
| 2 | §4 样例①（PH03） | rc0·CI-K-P14+CI-K-W02 |
| 3 | §4 样例②（PH02） | rc0·CI-K-P01/W09/P10/P16 |
| 4 | §4 样例③（PH01） | rc0·CI-K-T24/T22/C05/W01/W06 |
| 5 | §4 样例④（gate1+PH03） | rc0·CI-K-J01 |
| 6 | §4 样例⑤（PH02） | rc0·CI-K-J04/T23/P08 |
| 7 | §4 样例⑥（gate7+PH03） | rc0·CI-K-J03 |
| 8 | §4 样例⑦（gate2+PH03） | rc0·CI-K-C02/J02/C01 |
| 9 | §4 样例⑧（PH01） | rc0·CI-K-C03/C04 |
| 10 | §4 样例⑩（窄词 PH01） | rc0·0 行（零命中=数据） |
| 11 | 无 `--symptom` 直调 | argparse rc2·「--symptom is required unless --selftest」 |
| 12 | `--phase PH9` | argparse rc2·「invalid choice: 'PH9' (choose from PH00, PH01, PH02, PH03, PH04, PH05)」 |
| 13 | `--knowledge docs/nope.json --out <P>` | rc9·stderr「knowledge unreadable: …」「no output written (fail loud)」·out 未落盘（ls 实证不存在） |
| 14 | 零命中加 `--out <P>` | rc0·out 文件 0 字节（`wc -c`=0 实证） |
| 15 | `--symptom "三要素" --id CI-K-C06` | rc0·恰 1 行·phase=PH04·gate=CERT |
| 16 | `grep -c '^| '` QEQ 卡 | 15（含表头＝14 数据行）——与 CI_Set.md L101 口径一致 |
| 17 | 主文件样例①按原相位 PH02 重跑 | rc0·0 行——勘误一实证（推定相位≠冻结词表） |

本存档稿结构自验：章节 §0-§10 十一节齐（见 §10 后自验行）；三张主表（§3 相位表·§5 rc 表·§9/§10 表）行列计数由自验脚本复核——脚本与结果记于提交会话报文，本稿只登记结论行，正文不再引抄自验输出。
