# docs/ci-knowledge — CI 知识正典目录 README（中文原稿存档） | CI Knowledge Canon Directory README (Chinese original archive)

版本锚 Version anchor：中文原稿 v1.0·铸日 20261213；事实基线锚＝新全绿正典 head `0914145`〔run 49064485420〕。本文件是 `docs/ci-knowledge/README.md` 的 `.zh.md` sibling（仓 sibling 惯例·`.zh.md` sibling 同席所有）；本文件为中文原稿存档，知识条目以中文原稿为正源，英文面自本稿转写。

- 用途 Purpose. 本目录（`docs/ci-knowledge/`）是 CI 知识正典的仓内落位：把收官役与闭包落岸役沉淀的判例知识（病型族／七舞七炉／闭包断裂与深走查落岸法）铸成可查询、可溯源、可桥接的知识-锚-桥三层正典面，供各工作流第零步注入与协调系统按症候取用。
- 接口 Interface. 文档面 README（自身无代码面无退出码）；目录构成见 §6；查询面 CLI 契约转写见 §4；结构自验锚词表见 §8 证据账。
- 依赖 Dependencies. 权威知识源全部在仓外、只读引用：`D:/CI/cards/` 三卡＋cw-ci-sop `SKILL.md` v2.18＋`D:/CI/CI_Set.md`；知识源不入典拷贝正文，SOURCES 域（§8）记源路径＋贡献域。
- 证据 Evidence. 本 README 每一事实条目带一手锚（炉号／commit／卡行号）；铸造本稿的会话一手实读命令与结果记 §8 证据账。
- 退出码 Exit-codes. 文档面无自身退出码；§4 转写的查询面 rc 0/2/9 族以查询面正典件自身契约为准。

## 1. 定位与边界

本目录收**知识面**，不动**认证面**。CI 认证对象是 ConstructiveWorld-Set 仓（gate1-7 航道与 `scripts/gates/` 脚本在彼仓）；本目录所在的 rocqwash 仓承载 PRM 工具面与知识正典落位。两仓边界以 `D:/CI/REPO_BOUNDARY_MAIN_VS_SET.md` 与 `D:/CI/CI_Set.md` §〇仓域正典边界声明为准。

知识源引用纪律：**只读引用、不入典拷贝正文**——本目录正典件以 id（`CI-K-*` 形）引用知识条目，SOURCES 域记录源路径与贡献域，正文不整段复制卡面；卡是正源，本目录是可查询的衍生正典面。

## 2. 事实锚（绿判三要素在卷）

新全绿正典基线 head `0914145`·run 49064485420·attempt1 连续走完全航道 SUCCESS·1396 模块 COQCHK_ALL_PASS·gate2 CLEAN·gate7 19/19 clean·gate4 FAIL=0。

- 换代提交链（wave-2 收官二波·五提交全 GPG 线性链·软复位整合流成例）：`814349d`→`6842d85`→`9d3535c`→`5e985ab`→`0914145`。
- wave-1 七舞链（每舞一提交一炉号）：`dd2261a`→`bfdcefd`→`896aa0b`→`72d9c38`→`173bbcc`→`38b90d2`→`88c7837`。
- 十二炉全谱：48748313199／48751981715／48755887662／48764743587／48805461437／48863484557／48909423361∥48961190884／49014783946／49058908719／49063764278／49064485420（wave-1 ①–⑦＋wave-2 八–十二）。
- 绿判收官三要素：run 号＋conclusion＋COQCHK_ALL_PASS 三者齐方判绿（run conclusion 不可单凭轻信〔E-CI-RUNCONCLUSION-UNTRUSTED-20261105〕）。
- PRM 台账现役态：rocqwash docs 台账已 admitted 四域（doc-revision 三域＋closure-wave）。

## 3. 知识-锚-桥三层（本目录正典架构）

任何知识 id 均可溯源到炉号／commit／卡行，这是本目录正典面的成立条件，由三层共担：

| 层 | 职责 | schema（冻结） |
|---|---|---|
| 知识层 | 判例正典件：三卡知识条目 id 化铸卡 | `rocqwash-ci-knowledge/1` |
| 锚层 | 锚账：id↔炉号／commit／卡行号 双向账 | 随知识层 schema 走 |
| 桥层 | gate crosswalk：症候↔相位↔gate1-7 桥接 | `rocqwash-ci-gate-crosswalk/1` |

查询面输出 schema 戳为 `rocqwash-ci-knowledge-query/1`。三个新 schema 名异于现役四 schema（`rocqwash-prm-route/1`／`rocqwash-prm-score/1`／`rocqwash-prm-pack/1`／`rocqwash-prm-ledger/1`，本会话 grep 实证四常量行在册），零碰撞。

## 4. 查询面 CLI 契约（转写）

查询面正形（`tools/prm_ci_knowledge.py`，蓝图 W2 产物；落位后以该件自身 `--selftest` 为准，本节系契约转写非运行证据）：

```
python -I tools/prm_ci_knowledge.py --symptom <文本> [--phase PH0x] [--gate gateN] [--id CI-K-*] [--limit N] [--out P] [--knowledge FILE] | --selftest
```

- `--symptom`（症候轴）与 `--selftest` 为强制契约面：argparse 互斥条款，缺二者即 rc 2。
- `--symptom`／`--phase`（相位轴 PH0x 形 id）／`--gate`（gateN）／`--id`（`CI-K-*`）四轴可组合过滤；`--limit N` 截取；`--out P` 落盘；`--knowledge FILE` 换知识源文件（默认本目录正典件）。
- 输出为 JSON 行，每行必带 schema 戳 `rocqwash-ci-knowledge-query/1`。
- rc 族：0＝数据面（命中为零也是数据，不报错）；2＝usage（argparse 面）；9＝坏输入 fail-loud（stderr 点名且不写 `--out`）。
- `--selftest` 走冻结向量组，单行 `PASS`/`RED` 收口。

## 5. 知识域提要（三卡内容目录）与相位轴·gate 桥

### 5.1 病型族（源卡 E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211）

病根族定谳：stdlib `Qeq x y` delta 展开为 `(Qnum x * QDen y = Qnum y * QDen x)%Z`——plain `rewrite H` 按 Z 子式搜索 Q 层目标必空，报 `Found no subterm matching`。病型→修法对照表**14 数据行**（20261213 本机逐行复核：表头卡 L14·分隔 L15·数据行 L16-29 恰 14 行；`D:/CI/CI_Set.md` L101 同口径「旧口径 16 废」——**凡引 16 病型行者以 14 为准**）。wave-2 增补四判例：ISO 破折日期戳词面禁忌（正形＝`.v` 词面日期一律八位形 20261213）、异代 .vo 律、star_disc 移植范式（verbatim 摘块整段搬运）、Qle_QleS iff 桥正典（`proj2 Qle_bool_iff + discriminate`）。工艺定谳＝洋葱剥离循环：每轮编译→读日志→只修当前报错这一个错→再编译。

### 5.2 收官役七舞七炉（源卡 E-CI-FINALCERT-SEVENFURNACE-20261212）

wave-1 七舞直推 `dd2261a`→`88c7837`（七炉号 48748313199→48909423361）；五关判例：gate1 毒词 import 面律（`Lra`≠`Lqa` 一字差，`Lra` 拖经典实数层＝毒词）、coqchk 车道 argv 债与 `-norec` 换岸律＋gate2 std-surface 校准（裸名／点名结构性可分·三靶锚三测纪律）、gate7 born-clean 四病型族、退役双册同步律（order.txt＋`_CoqProject` 同提交删）、绿判收官三要素。wave-2 续卷八至十二炉（炉谱 48961190884→49064485420）＋判例族十型（DEP-PRECHECK 预检法／异代 .vo 律／ISO 破折禁忌／陈旧 json 假绿三验／取消在飞节约令／软复位整合流／R 锚号跨代复用＝房规／gate7 `--timeout 900` 长帽／Qle_QleS iff 桥／PRM 嵌入文档工作流范式）。

### 5.3 闭包断裂与深走查落岸法（源卡 E-CI-DEPPRECHECK-CLOSURE-20261213）

机理：CI 构建航道在编译环前设 DEP-PRECHECK（coqdep 全树依赖图预检·环前秒级 fail-fast）——依赖件本体缺席在任何编译开始前整 run 即毙（一手锚：炉 49014783946·head `6842d85` 三依赖件缺）。正形五律：①推前本地 DEP-PRECHECK 模拟律（正典化＝cw-ci-sop v2.18 §4 禁忌 24）②递归闭包走查法（python glob＋正则·源优先序 Main 仓 Live＞落岸准备区＞zt 回传沙箱·carriers 链 7 层深·全闭包 19 件落岸方放行）③异代 .vo 律（`makes inconsistent assumptions`＝异代铁证·从 `.v` 对本树重编即解）④落岸四步（verbatim→拓扑插册 R 锚→coprj→自底向上炉验）⑤侧车随绿随落。推岸前三问全过才准推：闭包走查零缺？／新件全从 `.v` 本树重编？／落岸四步齐＋侧车随绿随落？

### 5.4 相位轴与 gate 桥（诚实槽位）

- 相位轴 PH0x：工作流阶段轴，id 取 `PH0x` 形；轴值冻结词表由相位轴正典件置顶维护（schema `rocqwash-ci-knowledge/1` 冻结词表元组面），本 README 不转写轴值清单。
- gate1-7 脚本权威名（认证对象仓 `D:/ComplexAnalysis/ConstructiveWorld-Set/scripts/gates/` 本机 ls 实读）：`gate1_poison_guard.py`／`gate2_axioms_parser.py`／`gate3_cross_tree_diff.py`／`gate4_comment_guard.py`／`gate5_vodep_quarantine.py`／`gate6_statement_census.py`／`gate7_extract_run.py`。
- crosswalk 诚实槽位：gate3/gate5 在三卡＋SOP 中无专域判例——crosswalk 对应槽位**显式标「未铸待补」**，不许编造；后续判例入册时同轮补槽。

## 6. 目录构成与零冲突（16 席 24 文件分区分射）

- 本目录正典面由蓝图 16 席 24 文件**分区分射**铸造：每文件恰一 ownerSeat，席间文件集互斥；同席多文件（`.zh.md` sibling·CHANGELOG 双语）不构成跨席冲突。新增 22 件路径经 docs/ 与 tools/ 全列扫描确认零占用（含本目录整目录铸造前不存在，本会话 ls 实证）。
- 向后兼容承诺（本升级轮硬约束）：四旧面（`tools/prm_pack.py`／`prm_score.py`／`prm_route.py`／`prm_ledger.py`）源码零改动；`tools/mcp_server.py` 零改动（`SELFTEST_ROSTER_COUNT = 78` 不动·本会话 L288 实读）；`tests/run_tests.sh` 零改动；`docs/route-table-v2.md` frozen head 不动（route 面扩展只出规格）；新 rubric 名 `R-PRM-CI-1.0`，现役 `METRIC_RUBRIC = "R-PRM-1.0"` 原值不动（`tools/prm_score.py` L83 本会话实读）。
- 本升级轮唯一被触碰的既有文件＝根目录 `CHANGELOG.md`／`CHANGELOG.md.zh.md`（Keep-a-Changelog `[Unreleased]` 追加，系其自带接口）。

## 7. 使用方式：第零步注入与判例回灌

- 工作流第零步注入：任何 CI 相关工作流开工先查本目录正典面（症候轴 `--symptom`／相位轴 `--phase` 双轴取用），使第零步注入成为默认动作而非临场记忆。
- 判例回灌范式（判例⑩）：役毕判例以 PRM 嵌入工作流回灌技术文档——pack→盲判→route→score→ledger 全链（rocqwash CLI 面）；判例必须带一手锚（炉号/commit/裁决号），机械标签用 python 断言非中文 grep。
- 回归护旧面：四旧面回归套件独立可跑（不依赖本目录新件）；roster 集成缓议（并入需同步 `run_tests.sh`＋`tests/README.md` 计数且被 `tools/doc_lint.py` check 2 钉死，留后续轮）。
- R-PRM-CI 下版本供基础：rubric 正典件＋pack 范例件为下版本评审供数据支撑。

## 8. SOURCES（知识源账）与证据账

| # | 源路径 | 贡献域 |
|---|---|---|
| 1 | `D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md` | 病根族定谳·14 病型→修法对照·wave-2 四判例·洋葱剥离循环 |
| 2 | `D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md` | 七舞七炉·五关判例·wave-2 八至十二炉与判例族十型 |
| 3 | `D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md` | DEP-PRECHECK 机理·正形五律·推岸前三问 |
| 4 | `C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md`（v2.18） | §6·H 判例·§4 禁忌 23/24·版本链 |
| 5 | `D:/CI/CI_Set.md` | 现役基线锚·十二炉全谱·gate/preflight 体系·仓域边界 |

证据账（铸造本稿会话一手执行）：

- Read 三卡全文（QEQ 57 行／FINALCERT 68 行／DEPPRECHECK 52 行）＋`D:/CI/CI_Set.md` 全卷；QEQ 卡病型表逐行计数＝14 数据行（L16-29），与 CI_Set.md L101 口径互证。
- `ls D:/ComplexAnalysis/rocqwash/docs/`＋`ls docs/ci-knowledge/`：后者目录铸造前不存在（零占用实证）。
- `ls D:/ComplexAnalysis/ConstructiveWorld-Set/scripts/gates/`：gate1-7 脚本权威名七件实读在册。
- `grep -Hn '^SCHEMA = '` 四旧面：route L53／score L82／pack L128／ledger L75 四常量行实证。
- `grep -n SELFTEST_ROSTER_COUNT tools/mcp_server.py`→L288 `= 78`；`grep -n METRIC_RUBRIC tools/prm_score.py`→L83 `= "R-PRM-1.0"`。
- 结构自验：§8 锚词表全命中＋九节标题齐＋日期八位形（单行 PASS 收口，命令与输出见铸稿会话记录）。

## 9. 版本与变更

本 README 中文原稿 v1.0（20261213 铸）。本目录各正典件变更统一走根目录 `CHANGELOG.md`／`CHANGELOG.md.zh.md` 的 `[Unreleased]` 段追加（Keep-a-Changelog），不在各件内自记版本史。
