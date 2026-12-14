# 任务流嵌入指南：工作流第零步注入法（v1.1·20261213）

> **一句话**：任何工作流席（workflow seat）开工第一条命令不是改文件——先按当前症候/相位查 CI 知识查询面，把在册的约束·闸·技巧·修法注入工作记忆，再动手。
> **owner**：PRM-CI 升级实现席 9。上游契约：知识卡（docs/ci-knowledge/，S01）／查询面（tools/prm_ci_knowledge.py，S05）／gate crosswalk（docs/ci-gate-crosswalk.json，S07·schema `rocqwash-ci-gate-crosswalk/1`·2026-12-13 落盘——2026-12-14 fullrepair E8 席对账改锚：本文 v1.0/v1.1 曾引的 `docs/ci-gate-crosswalk-v2.md` 不存在，落盘正形即此 JSON）。本指南按冻结契约正形引用三者；实现轮次并行落盘时以各面实际文件为准。
> **现役基线锚**：新全绿正典 head `0914145`〔run 49064485420·attempt1 连续走完全航道·1396 模块 COQCHK_ALL_PASS·gate2 CLEAN·gate7 19/19 clean·gate4 FAIL=0〕（源：D:/CI/CI_Set.md L1）。

## 1. 第零步注入法（为什么与三行正形）

CI 判例的暴露点几乎全在闸上（gate1 毒词／gate4 词面屏／DEP-PRECHECK 依赖预检／gate7 提取面／gate2 摘要面），而判例的正形约束早已在册——不查就用＝把白烧过的炉再烧一遍（炉谱实证：48748313199→49064485420 十二炉，见 D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md 十二炉谱）。因此定立工作流第零步：

1. **报症候**：拿当前红面/任务面最扎眼的词面当 `--symptom`（真实报错原文、禁忌词、卡名词——见 §4 样例）。
2. **报相位**：按 §3 映射表选 `--phase PH0x`；已知闸号加 `--gate gateN` 收窄。
3. **注入执行**：命中条目按其「约束/闸/技巧/修法」域执行；**命中为零也是数据**（rc0，见 §5）——如实记「无在册判例」后放宽词面重查，禁编造条目充数。

第零步只注入不裁决：查询面给的是在册正形与反例，工作流席仍按自己的任务书判定适用性；注入动作本身不改树、不碰闸脚本。

## 2. 取用入口 CLI 正形（冻结契约面）

```text
python -I tools/prm_ci_knowledge.py --symptom <文本> [--phase PH0x] [--gate gateN] [--id CI-K-*] [--limit N] [--out P] [--knowledge FILE] | --selftest
```

- `--symptom` 与 `--selftest` 为**强制契约面**：二者缺一即 argparse 拒收（rc2，usage 面）。
- 输出为 JSON 行，每行必带 schema 戳 `rocqwash-ci-knowledge-query/1`；条目本体 schema 为 `rocqwash-ci-knowledge/1`（词表归知识卡）。
- `--id CI-K-*` 直取卡行：**id 词表归知识卡所有，本指南不代铸任何具体 id**——取 id 先查卡或 crosswalk。
- `--knowledge FILE` 显式换库；默认知识库路径由查询面实现定义。
- 运行位：rocqwash 仓根（`cd D:/ComplexAnalysis/rocqwash`）＋ `python -I` 隔离模式；零网络零子进程同四旧面纪律。
- 本轮查询面只经 **CLI 直调**——skill_query 注册通道未开（mcp roster 78 不动），工作流席勿等待不存在的 MCP 工具名。

## 3. PH00-PH05 相位→取用映射表

| 相位 | 工作流时刻 | 典型真实症候词 | 取用锚（gate·判例族） | 第零步注入什么 |
|---|---|---|---|---|
| PH00 | 开工注入（本文件本身） | 任务面无红·仅「开工」 | 全域·--limit 收窄 | 本指南＋任务相关卡行清单 |
| PH01 | 构造与词面（写 .v／修词面） | `Found no subterm matching`／`UNDEFINED EVARS`／`Cannot find witness`／gate4 日期戳 FAIL | gate4 词面屏·QEQ 16 病型表 | 病型→修法对照（setoid_rewrite／作用域标注／八位日期形等） |
| PH02 | 本地预检（闸前移·推岸/移植/跨会话批） | 推岸批量新件／`module-not-found`／`makes inconsistent assumptions` | DEP-PRECHECK 模拟律·异代 .vo 律·跨线四闸 | 推前闭包走查正形＋源优先序＋「.vo 从 .v 重编」 |
| PH03 | 闸内判读（gate1-7 红面/判绿面） | `Lra`／`order entry … missing`／`Obj.magic`／gate2 `DIRTY`·Axioms 点名／陈旧 json 假绿 | gate1 毒词律·禁忌 23 双册同步·gate7 四病型·gate2 std-surface 校准·假绿三验 | 红判分层落刀处方＋绿判三验/三要素 |
| PH03（玩具级/GRADE 红判层·v1.1 增行） | 闸内判读——证明分级审计（波内预演闸 TG3-TG7） | GRADE 注释缺失／GRADE 标 `T` 而 tactic 全 `reflexivity`/`lia`（伪 T 级 false_green）／`Proof. intros. reflexivity. Qed.` 玩具形／`intros. lia. Qed.` lia-only 形／proof body 零 Definitions 消费／proof body 引用自身 Thm 名 | 玩具七闸 TG3-TG7（TG 前缀＝波内预演闸·禁与 gate1-7 真闸混写）→白皮书指针（跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md §二-§三·§七）·MCP 候选工具 proof_grade_audit／toy_proof_scan（候选未注册·勿等） | 分级审计取用：TG3 命中标 C 禁计 T·TG4 命中标 M 禁计 T·TG5 零消费＝TOY 红·TG6 循环＝红·TG7 缺失/错标＝红（零容忍）——C/M 不计非平凡 KPI·T 级计数＝唯一真实 KPI |
| PH03（ext 源外部权威锚层·v1.2 增行） | 认证航道面——ext 源融合正典 25 条（全 `gate=CERT`·`0914145`/run `49064485420`） | `Salikhov` Poincaré 根限·Jury 整数闭合／`Niven` 四槽 Set 载装配／`Banach` 非交换尾界 `esp_diff_le_tail`／`Stoneham` 移位恒等／`piu_mu` `Hesc` 消解／`Pinsker` `p2_c`／`Chudnovsky` 二分合并／`EquidistModulus`／Zeilberger–Zudilin 笼界 `ρ=(3/20)^n` | `ci-knowledge.json` ext 融合 25 条：`CI-K-J07..J11/J14/J15`（7 判例）＋`CI-K-C07..C24`（18 校准正典）·`ext:{url,quote}` 落 `anchors.refs` 与 `anchor-ledger.jsonl`·route E 族 E01/E02/E04/E06/E07/E10/E12/E13/E15 | 注入外部权威定理原源、反例禁界与 Set 构造对照表；编译/计算核姐妹条目（含 `map-nth` `P17-P20`·`T25-T26`·`W11-W27`）跨查 `--phase PH02`/`--phase PH01` |
| PH04 | 收官推岸（落岸/整合/取消） | 「准备推岸」「落岸」「并行会话已推岸」「必红炉」 | 推岸前三问·落岸四步·软复位整合流·取消在飞节约令·绿判三要素 | §7 三问强制通过＋四步对账＋线性链正形 |
| PH04（ext 源边界锚与证书层·v1.2 增行） | 收官绿判与基线面——ext 源融合正典 5 条（全 `gate=CERT`·`0914145`/run `49064485420`） | `Bugeaud` 三族数字结构禁止与 **Bailey 2012** 边界锚／`μ(π)≤2` 保守已证锚（ZZ `μ(π)≤7.103`·`α=8`）／`Machin-like` 交错尾界与 `BBP-spigot` 双路径逐块余量对齐证书（`pi_hex_1g_v2`） | `ci-knowledge.json` ext 融合 5 条：`CI-K-J06/J12/J13`（3 判例）＋`CI-K-T27/T28`（2 禁忌）·`ext:{url,quote}` 落 `anchors.refs` 与 `anchor-ledger.jsonl`·route E 族 E03/E08/E11 | 注入收官声明诚实边界：禁将未证猜想（π 正规性/`μ(π)≤2`）冒充已证定理，须锚定 Bailey 2012 实证边界或 ZZ 保守上界，并用双路径余量＋64 位素数模证成数据面 |
| PH05 | 役毕回灌（判例→卡→查询面） | 「役毕」「新判例沉淀」 | PRM 嵌入工作流范式（判例⑩） | pack→盲判→route→score→ledger 回灌链＋一手锚纪律 |

gate 名取自 CI_Set.md 关卡行正典注：gate1-7＝「毒闸/注释闸/语句普查/提取执行/vo 检疫/公理哨/coqchk」（D:/CI/CI_Set.md L40）。玩具七闸 TG1-TG7＝白皮书 §三 波内预演闸（TG 前缀为消歧正形·禁与 gate1-7 真闸混写）。

### 各相位取用细则

- **PH01 构造与词面**：Qeq 系改写病根＝`Qeq` delta 展开为 Z 层子式，plain `rewrite` 任何 Q 层目标必空（QEQ 卡 L8-10）；修法走 setoid_rewrite 或 unfold 后纯 Z 层 lia/exact。词面禁忌三类必查：八位日期字面（§4 禁忌 20）、ISO 破折形（§6·H 判例 6）、五字段冒号形——正形「.v 词面日期一律规范八位形 20261213」（SKILL.md L445）。QleS 载体屏障＝「无 relation 实例可合成（UNDEFINED EVARS |- crelation Q）」——先展开 Qle 走纯 Qle 层收口（QEQ 卡 L26）。
- **PH02 本地预检**：禁忌 24 原文「凡供给/移植/跨会话批量推岸（新件带依赖闭包落位），推前必须在本地模拟 CI 的 DEP-PRECHECK」（SKILL.md L290）；走查递归到底——「实测 carriers 链 7 层深仍须展开到底」「全闭包 19 件落岸方放行」（DEPPRECHECK 卡 L44）；源优先序 Main 仓 Live＞落岸准备区＞zt 回传沙箱（同卡 L44/L290）。
- **PH03 闸内判读**：红判先分内容红/尾部红再落刀（FINALCERT 卡 L36）；每闸判读锚：gate1（Lra≠Lqa 一字差·「零 `lra` 调用的文件也不豁免（import 词面即入屏）」·SKILL.md L438）、BUILD 双册「模块退役（归档/删除 .v）必须同提交删 order.txt 行＋_CoqProject 裸基名行」（禁忌 23·SKILL.md L441）、gate7（四病型＋重闭包件「显式 `--timeout 900` 重读」·FINALCERT 卡 L58）、gate2（std-surface 校准·裸名/点名结构性可分·CI_Set.md 注二）、判绿三验「①全新 json 路径（轮次/时戳命名·禁固定路径复用）②EXIT 真取（无管道）③EXIT 与 verdict 字段双验咬合——缺一禁判绿」（SKILL.md L446）·判绿三要素「run 号＋conclusion＋COQCHK_ALL_PASS 三要素齐方判绿」（FINALCERT 卡 L36）。
- **PH03 玩具级/GRADE 红判层（v1.1 增行·20261213）**：编译绿≠合规——玩具级证明与 GRADE 失守在本层判红（白皮书 §一.三「能编译不等于合规」）。取用面＝白皮书指针《证明体分级审计与玩具级防线》v1.0（D:/ComplexAnalysis/attn/跨线资产/分析与工单/）：§二 C/M/T 分级——C＝vm_compute/reflexivity 计算证书面·M＝lia/Lqa/omega 算术推理面（两者均**不计**非平凡定理 KPI）·唯 T＝结构推理面计 KPI；§三 玩具七闸（TG 前缀消歧·禁与 CI gate1-7 真闸混写）——TG3 reflexivity 玩具（`Proof. intros. reflexivity. Qed.`·命中标 C 禁计 T）／TG4 lia-only（仅 lia/Lqa/omega 无结构 tactic·命中标 M 禁计 T）／TG5 工程价值（Definitions 消费计数·0 消费＝TOY 红）／TG6 自引用循环＝红／TG7 GRADE 标注（缺失＝红·与实际 tactic 不匹配＝红）；§七 零容忍律——伪 T 级（GRADE 标 T 而实际 tactic 全 C/M）＝false_green·机械拒绝。MCP 候选工具 proof_grade_audit／toy_proof_scan 为白皮书 §六 候选·roster 未注册——勿等待不存在的 MCP 工具名（§2 纪律）。该层知识项尚未入 ci-knowledge 正典：第零步按此层症候词查询得零命中（rc0）＝数据，取用按白皮书指针注入。
- **PH03 ext 源外部权威锚层（v1.2 增行·20261214）**：`docs/ci-knowledge/ci-knowledge.json` 融合 `ci-knowledge-ext.json` 56 条外部权威锚后（总计 103 条），PH03 新增 **25 条**（全部 `gate=CERT`·一手锚 `0914145` / run `49064485420`·`ext:{url,quote}` 锚入 `anchors.refs` 与 `anchor-ledger.jsonl`）：①`precedents` 7 条——Banach 非交换指数尾界 `esp_diff_le_tail`/Cauchy/`bpa_binom`（`CI-K-J07..J09`·Mathlib4＋MSE 3625270 反例边界）、Niven 路线 π 无理性 Set 载四槽装配（`CI-K-J10/J11`·对照 Mathlib4 Cartwright）、Chudnovsky 交叉 GCD 约去规范化（`CI-K-J14`·SO33618522）、Stoneham `α_{2,3}` BBP 移位恒等式轨道机械与基-2 正规性等分布桥（`CI-K-J15`·Bailey–Crandall 2002 Theorem 3.2/4.8）；②`calibration_canon` 18 条——Salikhov 三阶递推 Poincaré 根限与 Jury 整数闭合（`CI-K-C07..C09/C11`）、`piu_mu` 逃逸前提 `Hesc` 量化消解（`CI-K-C10/C12`）、`μ(π)≤2` 幂预算渲染链（`CI-K-C13/C14`）、两点 Pinsker `p2_c` Bishop 界/Canonne KL-TV 界谱/Boltzmann 收缩（`CI-K-C15..C17/C19`）、Machin-like 交错尾界（`CI-K-C18`）、Zeilberger–Zudilin 笼界 `ρ=(3/20)^n` 与 `artanh` 尾界（`CI-K-C20/C21/C23/C24`）、`C0_EquidistNormal` 星偏差代理桥（`CI-K-C22`）。跨相位联动：编译与构造侧姐妹条目共 26 条分落 `PH02`（9 条 `BUILD`：`map-nth` 单步 `vm_compute`/ring/Qeq `CI-K-P17..P20`·Champernowne `P21`·Lambert Padé `P22..P23`·Banach/piu_mu 禁界 `T25..T26`）与 `PH01`（17 条 `BUILD`：`CI-K-W11..W27`），认证席触及计算核或构造细节时跨查对应相位或 `docs/route-ci-extension-v1.md` §3.6 E 族行。查询面现状注记（20261214 实跑）：56 条 ext 源条目全过 `ci_knowledge_validate.py`（103 条 `red=0 ok=true`）与 `prm_ci_knowledge._validate_entry`（0/56 失败），惟正典中既有白皮书项 `CI-K-T04/T05` 使用多值 `phases` 列表使当前 CLI 实调返 `rc=9` fail-loud（§6 纪律），待单值 `phase` 对齐后 CLI 直调即命中，对齐前直读正典 id 或 route §3.6。
- **PH04 收官推岸**：三问未全过禁止推（§7）；整合走软复位线性链（SKILL.md L447）；必红在飞炉即断节约（判例⑤）。
- **PH04 ext 源边界锚与证书层（v1.2 增行·20261214）**：融合正典在 PH04 新增 **5 条**（全部 `gate=CERT`·一手锚 `0914145` / run `49064485420`）：①`CI-K-J06`——Bugeaud 式有限测度数字结构禁止定理（长常值游程/截断有理窗/周期块重复三族统一 `hit-versus-size`），对 π 正规性未证面以 **Bailey et al. 2012** 实证正典为边界锚（PH01 姐妹 `CI-K-W11/W12`）；②`CI-K-J12/J13`——Machin-like `arctan` 交错尾界与 BBP-spigot 双路径逐块无歧义余量对齐证书（Bellard `pipcrecord.pdf §3` 模板、`pi_hex_1g_v2` 10⁹ hex 数据面＋64 位素数模校验，PH03 姐妹 `CI-K-C18`）；③`CI-K-T27/T28`——`μ(π)≤2` 声明的搜索预算禁界，严分「未证猜想/非有效充分大 q」与「已证保守锚 Zeilberger–Zudilin `μ(π)≤7.103205334137...`/`α=8` 整数预算槽」及 MathWorld eq.(1)/(4) 双向等价边界（PH03 姐妹 `CI-K-C13/C14`）。收官席出绿判/论文声明/数据面证书前须核此 5 条，严防边界声明越界。
- **PH05 役毕回灌**：判例⑩正形「役毕判例以 PRM 嵌入工作流回灌技术文档（pack→盲判→route→score→ledger 全链·rocqwash CLI 面」（FINALCERT 卡 L60）——新判例带一手锚（炉号/commit/裁决号）入卡后，第零步下轮即可命中。

## 4. 第零步调用样例（真实症候词）

以下症候词全部取自三卡与 SOP 的真实报错原文（引文见 §9 SOURCES）。运行位均为 rocqwash 仓根＋`python -I`。

```text
# ① 异代 .vo 假红（PH02·DEPPRECHECK 卡判例②）
python -I tools/prm_ci_knowledge.py --symptom "makes inconsistent assumptions" --phase PH02 --limit 5
#    预期注入：异代 .vo 律——唯一解＝从 .v 对本树重编·禁外来 .vo 混本树缓存

# ② Qeq 改写空咬（PH01·QEQ 卡病根族）
python -I tools/prm_ci_knowledge.py --symptom "Found no subterm matching" --phase PH01 --limit 5
#    预期注入：plain rewrite 咬 Qeq＝搜 Z 子式必空——改 setoid_rewrite 或 unfold 后 Z 层收口

# ③ 推岸批量新件（PH02·禁忌 24）
python -I tools/prm_ci_knowledge.py --symptom "推岸 批量 新件 依赖闭包" --phase PH02 --limit 5
#    预期注入：推前本地 DEP-PRECHECK 模拟——coqdep 递归闭包走查零缺才准推

# ④ gate1 毒词（PH03·收官役炉①）
python -I tools/prm_ci_knowledge.py --symptom "Lra 毒词 import" --gate gate1 --phase PH03 --limit 5
#    预期注入：Lra≠Lqa 一字差——import 词面即入屏·零 lra 调用文件不豁免

# ⑤ 退役残行（PH03·收官役炉③·禁忌 23）
python -I tools/prm_ci_knowledge.py --symptom "order entry missing 退役" --phase PH03 --limit 5
#    预期注入：退役双册同步律——order.txt 行＋_CoqProject 裸基名行同提交删

# ⑥ gate7 提取面 born-clean（PH03·四病型族）
python -I tools/prm_ci_knowledge.py --symptom "Obj.magic born-clean 提取" --gate gate7 --phase PH03 --limit 5
#    预期注入：四病型族处方＋重闭包件 --timeout 900 显式长帽重读

# ⑦ gate2 摘要面 DIRTY（PH03·std-surface 校准）
python -I tools/prm_ci_knowledge.py --symptom "gate2 DIRTY Axioms 点名" --gate gate2 --phase PH03 --limit 5
#    预期注入：裸名/点名结构性可分——点名豁免＋三靶锚硬计＋裸名硬计

# ⑧ 推岸前最后一查（PH04·三问嵌入）
python -I tools/prm_ci_knowledge.py --symptom "推岸前三问 落岸四步" --phase PH04 --limit 5
#    预期注入：§7 三问全文＋落岸四步对账单

# ⑨ 查询面自检（开工先验·不占炉）
python -I tools/prm_ci_knowledge.py --selftest

# ⑩ 零命中也是数据（rc0）——词面过窄时放宽重查
python -I tools/prm_ci_knowledge.py --symptom "某个过窄的自造词" --phase PH01
#    预期：rc0·命中 0 条 JSON 行＝数据「无在册判例」——放宽词面或换相位轴重查，禁编造
```

落盘形：需要留档时加 `--out P`（如 `--out D:/ComplexAnalysis/attn/_prm/stepzero-injection.jsonl`）；rc9 时查询面**不写 --out**（§6）。

## 5. rc 判读表（0 数据／2 usage／9 知识面红）

rc 语义与现役四旧面同族（同构锚：tools/prm_route.py L35「0 routed (a route is data, never an error)」；tools/prm_score.py L261「no score written (fail loud)」；tools/prm_ledger.py L31-33 rc 族含 1=selftest red）。

| rc | 面 | 语义 | 工作流席动作 |
|---|---|---|---|
| 0 | 数据面 | 查询成立，命中条目随 JSON 行返回；**命中为零也是数据**，不是错 | 有条目按条目域执行；零命中记「无在册判例」并放宽重查 |
| 2 | usage | 调用形错（缺 `--symptom`/`--selftest`、非法 choices 等 argparse 拒收） | 修正命令行重调；不产生任何输出文件 |
| 9 | 知识面红 | 知识库文件不可读／记录坏／词表非法——fail-loud：stderr 点名且**不写 `--out`** | 停注入·按 §6 失败语义上报；禁降级裸奔开工 |

验证面备注：配套验证器（rocqwash-ci-knowledge 验证族）另有 `rc1＝selftest red`（同构 prm_ledger.py rc 族）；查询面自身无 rc1。

## 6. 失败语义：知识面红≠工作流红·fail-loud 上报

1. **知识面红≠工作流红**：rc9 只判定知识面自身坏（`--knowledge` 文件不可读、记录结构坏、冻结词表非法），它**不是**对工作流任务的红判——但第零步被红＝注入失败，任务失去在册约束护网。
2. **禁降级裸奔**：注入失败后「跳过取用直接开工」是被禁动作——未注入即动手＝把白烧过的炉再烧一遍（§1 十二炉谱）。
3. **fail-loud 上报三正形**（同构 prm_score.py rc9 纪律：stderr 点名且不写 --out）：①保留 stderr 点名原文（文件＋记录位）不转述不吞；②确认无半截 `--out` 产物残留（查询面契约保证）；③把点名上报障面/任务书（escalate 或登记），知识面修复后**重跑第零步**再开工。
4. **零命中不是红**：rc0 命中 0 条如实记「无在册判例」，放宽词面／换轴（symptom→phase→gate）重查；若工作流席确认该症候属新病型，走 §PH05 回灌链铸卡——「判例必须带一手锚（炉号/commit/裁决号）」（FINALCERT 卡 L60）。

## 7. 推岸前三问嵌入（DEPPRECHECK 卡 How-to-apply）

任何工作流席进入「准备推岸/落岸/交批」时刻（PH04），第零步注入必须包含三问且**三问全过才准推**。DEPPRECHECK 卡 How-to-apply 原文（D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md L49）：

> 推岸前三问全过才准推——①闭包走查零缺？（递归到底·源优先序取正）②新件全部从 .v 本树重编？（无外来 .vo 混入）③落岸四步齐＋侧车随绿随落？（插册/coprj/炉验/侧车四面对账）·在飞炉若走查判注定红→即断节约（判例⑤）

嵌入正形（工作流席操作序）：

1. 第零步先查：`--symptom "推岸前三问 落岸四步" --phase PH04`（样例⑧）。
2. 逐问对账：①闭包走查零缺（递归到底·禁一层截断）②新件全从 .v 本树重编（异代 .vo 律）③落岸四步齐——verbatim 落位／order.txt 拓扑位插入＋R 锚行／_CoqProject 裸基名行同提交登记／自底向上炉验，侧车随绿随落（对账词面据 DEPPRECHECK 卡 L46-47）。
3. 任一问不过＝禁 push；在飞炉若走查判注定红→即断节约（判例⑤·runner 腾窗）。
4. 推岸整合走软复位线性链：「并行会话已推岸后本地整合标准式＝`git reset --soft origin/main`→重 stage 净增量→线性提交」（SKILL.md L447）；禁 merge/rebase 拉叉、禁硬复位弃劳动。

## 8. 工作流席嵌入检查单（五条）

1. 开工第一条命令＝第零步查询（CLI 直调·`python -I`·仓根）。
2. 症候词用报错原文/卡名词，不自造近义改写（§4 十样例的词全部真实在卷）。
3. rc 判读按 §5：0 消费／2 改命令／9 停手上报（§6）。
4. id 直取（`--id`）前先查卡或 crosswalk 取真实 id；不代铸。
5. 推岸时刻 §7 三问强制；判绿时刻守三验/三要素（PH03 锚）。

## 9. SOURCES 域（只读引用·不入典拷贝）与版本兼容

知识源只读引用，条目本体归知识卡落盘，本指南不拷贝正文进任何数据面：

| 源 | 贡献域 |
|---|---|
| D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md | §2/§3 PH02·§7 三问全文（L49）·异代 .vo 律（L45）·闭包走查正形（L44） |
| D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md | §3 PH01·§4 样例①②（病根族 L8-10·16 病型表 L16-29） |
| D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md | 十二炉谱·五关判例（L31-36）·判例⑩ PRM 范式（L60）·gate7 长帽（L58） |
| C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md | §4 禁忌 20-24（L286-290）·§6·H 判例 1-8（L438-447） |
| D:/CI/CI_Set.md | 基线锚（L1）·gate1-7 关卡正典名（L40）·现役注一二三（L42-44） |
| tools/prm_route.py·prm_score.py·prm_ledger.py | §5 rc 判读同构锚（L35／L258-262／L31-33） |
| docs/ci-knowledge/ci-knowledge.json（20261214 融合正典·103 条） | §3 PH03/PH04 v1.2 ext 增行的数据源（core 42＋白皮书 T01-T05 5 条＋ext 56 条；`ci_knowledge_validate.py` 103 条 `red=0 ok=true`） |
| docs/ci-knowledge/ci-knowledge-ext.json | 外部权威锚 56 条融合正源（`P17-P23`/`J06-J15`+`W11-W27`/`T25-T28`/`C07-C24`；PH03 25 条＋PH04 5 条＋PH01/PH02 26 条·URL 锚链同步 `anchor-ledger.jsonl`） |

- **版本兼容**：本文件为新增文档，不触碰四旧面（pack/score/route/ledger）源码、mcp_server.py（roster 78 不动）、run_tests.sh、route-table-v2 frozen head；CHANGELOG 由变更账席位统一收口。**CI workflow 嵌入不在本轮范围：现为零嵌入**——2026-12-14 fullrepair E8 席实测 `.github/workflows/`（ci.yml／mac-verify.yml／selfevolve-cron.yml／selfheal.yml 四件）对 `prm_ci_knowledge`／`ci_knowledge` 零引用（grep rc=1 双查），第零步取用全走 §2 CLI 直调；workflow 嵌入轮次另立工单，不在本指南 v1.x 承诺内。
- **修订谱（lineage）**：v1.0（20261213）首版＝第零步注入法十样例。v1.1（20261213）增量＝§3 PH03 增「玩具级/GRADE 红判层」取用行＋取用细则行＋闸号消歧注——锚源＝白皮书 v1.0（D:/ComplexAnalysis/attn/跨线资产/分析与工单/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md）；中文存档 `.md.zh.md` 同席同步同增行；不动既有行列语义。
- **修订谱续（v1.2·20261214）**：additive-only 追补＝§3 PH03 增「ext 源外部权威锚层」（25 条·`CI-K-J07..J11/J14/J15`＋`CI-K-C07..C24`）、PH04 增「ext 源边界锚与证书层」（5 条·`CI-K-J06/J12/J13`＋`CI-K-T27/T28`）两表行＋两细则行＋§9 SOURCES 两行，并附 PH01/PH02 姐妹 26 条（含 `map-nth` `P17-P20`）跨相位指路及 `prm_ci_knowledge.py` 对 `CI-K-T04/T05` `phases` 报 `rc=9` 现状诚实注；中文存档 `.md.zh.md` 同步同增行；既有一切行列一字不动。
- **后续挂钩**：查询面/知识卡落盘后，本指南 §2 CLI 与 §5 rc 表即得实跑验证；crosswalk（S07）已落盘为 `docs/ci-gate-crosswalk.json`（schema `rocqwash-ci-gate-crosswalk/1`，2026-12-13），§3「取用锚」列的 id 直取链即可挂接（另一轮次执行）。
