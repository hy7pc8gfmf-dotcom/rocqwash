# PRM 路由面 CI 域扩展规格 v1 中文原稿存档 | route-ci-extension-v1 | 20261213

> **状态**：规格·候令（只出规格，不落实现——route 面扩展的任何代码实现归后续轮）。
> **owner**：实现席12（同席所有）；英文面 `docs/route-ci-extension-v1.md` 为同席 sibling，后轮自本原稿转铸。
> **冻结面声明**：本规格不改任何现役面——`docs/route-table-v2.md` frozen head 不动、PRM 四旧面源码零改动、`mcp_server.py` roster=78 不动、`tests/run_tests.sh` 零改动（详 §7）。
> **日期形**：本文档一律八位形 20261213（cw-ci-sop v2.18 §6·H wave-2 判例③：md 文档两形皆可·优先八位；.v 词面禁 ISO 破折形）。

**目的（Purpose）**。为 PRM 路由面（现役 `tools/prm_route.py`，schema `rocqwash-prm-route/1`）向 CI 知识域的扩展出一张可机械落地的规格：把收官役十二炉沉淀的病型族（症候）映射到处置路由，使任何 CI 症候可溯源到炉号/commit/卡行，并使工作流第零步的知识注入成为默认动作。
**接口（Interface）**。本文档为规格面，自身无 CLI；其规定的未来查询面 CLI 契约形见 §4，未来扩展面 CLI 草案与 schema 提案名见 §4.2，路由表草案见 §5。
**依赖（Dependencies）**。知识源只读引用不入典拷贝正文（源路径＋贡献域见 §8 SOURCES）；未来实现面契约同构 PRM 四旧面：纯函数＋IO 分离、Python 3 标准库 only、零网络、零子进程（同 `tools/prm_route.py:28`）。
**证据（Evidence）**。§2 记现役基线一手锚；§5 路由表草案每行带「卡行号＋炉号/commit」双锚；本稿铸稿时已按 §9 执行结构自验（锚行号存在性＋引文逐字＋词表可解析）。
**退出码（Exit-codes）**。本文档自身无运行时退出码；其规定的未来路由面 rc 族见 §6（0/2/9＋1=selftest red）。

## 1. 范围与非目标

**范围**：
1. 定义 CI 域路由输入轴四条：症候轴（symptom-class）、相位轴（phase）、关卡轴（gate）、id 直取轴（CI-K-*，归 S01 铸卡正典，本规格只约定引用格式）。
2. 冻结词表草案：SYMPTOM_CLASSES／PHASES／GATES／DISPATCH_ROUTES 四元组（§3），实现轮照抄冻结、修订须同轮重冻结（同 `tools/prm_route.py:19`「frozen; a rubric amendment re-freezes it in the same round」纪律）。
3. 路由表草案：症候×相位×关卡→处置路由，每行一手锚（§5）。
4. 未来路由面的契约同构条款与 `--selftest` 冻结向量组（§6）。

**非目标**：
1. 不实现任何工具文件——`tools/prm_ci_knowledge.py`（S05）、`tools/prm_ci_route.py`（本规格提案）均未落盘，本规格只钉契约。
2. 不动 `docs/route-table-v2.md`——该表是 skill_query 症状→席路由表（frozen head：S1-S13 裁决），与本规格的 PRM 判定路由面是两个不同面，互不覆盖。
3. 不动现役四 schema 与三新 schema（`rocqwash-ci-knowledge/1`／`rocqwash-ci-knowledge-query/1`／`rocqwash-ci-gate-crosswalk/1`）——本规格提案的扩展面 schema 名另起（§4.2）。
4. 不注册 skill_query（roster=78 不动）。

## 2. 现役基线与一手锚

- 新全绿正典基线：head `0914145`·run `49064485420` success·attempt1 连续走完全航道·1396 模块 COQCHK_ALL_PASS·gate2 CLEAN·gate7 19/19 clean·gate4 FAIL=0。
- 七舞提交链（全 GPG·软复位整合流成例）：`814349d`→`6842d85`→`9d3535c`→`5e985ab`→`0914145`。
- 十二炉谱：48748313199→48751981715→48755887662→48764743587→48805461437→48863484557→48909423361∥48961190884→49014783946→49058908719→49063764278→49064485420。
- 病型正源：`D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md` 病型→修法对照表 **14 数据行**（L16-29；本席铸稿实测 `grep -c '^| '`＝15 含表头，与 CI_Set.md 四·D「14 病型行·旧口径 16 废」咬合）＋wave-2 增补判例（L38-43）。
- 判例单源：cw-ci-sop v2.18 §6·H（判例 1-8）＋§4 禁忌 23/24；收官役卡 `E-CI-FINALCERT-SEVENFURNACE-20261212.md` 五关判例（L31-36）；闭包卡 `E-CI-DEPPRECHECK-CLOSURE-20261213.md` 五律（L42-47）。

## 3. 输入轴与冻结词表草案

四元组为模块级常量置顶（同 `tools/prm_route.py:53-57` 与 `tools/prm_score.py:82-91` 形），实现轮原样照抄；标签一律英文机械形，供 python 断言（判例⑩：机械标签用 python 断言非中文 grep）。

```
SCHEMA = "rocqwash-prm-ci-route/1"          # 提案名，冻结于实现轮（§4.2）
PHASES = ("PH0", "PH1", "PH2", "PH3", "PH4", "PH5")
DEFAULT_PHASE = "PH2"                        # 文档化默认，非猜测（同 prm_route.py:57 DEFAULT_CONFIDENCE 纪律）
GATES = ("gate1", "gate2", "gate3", "gate4", "gate5", "gate6", "gate7",
         "s3", "s4", "build", "coqchk", "dep-precheck", "verdict")
SYMPTOM_CLASSES = (
    "plain-rewrite-qeq",      # QEQ 卡 L16
    "rewrite-multi-comma",    # L17
    "paren-period-seq",       # L18
    "scope-stacking",         # L19
    "name-shadowing",         # L20
    "qmake-type-slot",        # L21
    "inject-z-type-slot",     # L22
    "record-brace-missing",   # L23
    "ctor-args-missing",      # L24
    "lia-context-flaky",      # L25
    "qle-carrier-setoid",     # L26
    "z-mul-normalize",        # L27
    "iso-date-literal",       # L28（wave-2 判例③）
    "crossgen-vo",            # L29（判例②）
    "gate1-toxic-import",     # 收官卡判例 1
    "coqchk-argv-debt",       # 判例 2
    "gate2-std-surface",      # 判例 2 副作用面
    "gate7-born-clean",       # 判例 3 四病型族
    "order-registry-residue", # 判例 4＝禁忌 23
    "stale-json-fakegreen",   # wave-2 判例④
    "dep-precheck-miss",      # 禁忌 24＝wave-2 判例①
    "unfated-furnace",        # wave-2 判例⑤
    "soft-reset-diverge",     # wave-2 判例⑥
    "verdict-trust-gap",      # 绿判三要素盲信面（E-CI-RUNCONCLUSION-UNTRUSTED-20261105）
)
DISPATCH_ROUTES = (
    "card-consult",        # 读专域卡（§5 表给出卡名＋行号）
    "sop-consult",         # 读 cw-ci-sop 条款（§6·H 判例／§4 禁忌）
    "local-precheck",      # 本地预检模拟（DEP-PRECHECK／四闸预跑）
    "wordface-fix",        # 词面修复（改写/作用域/括号/日期形归一）
    "recompile-from-v",    # 弃外来 .vo，从 .v 对本树重编
    "registry-sync",       # order.txt＋_CoqProject 双册同步
    "verdict-three-proof", # 判绿三验（全新 json 路径＋EXIT 真取＋EXIT/verdict 双验咬合）
    "red-dispatch",        # 红件分诊（含取消在飞节约令）
)
```

- 相位语义：PH0=知识注入（工作流第零步）／PH1=推岸前预检／PH2=编译循环（洋葱剥离）／PH3=门闸分诊（gate1-7）／PH4=落岸四步／PH5=收官判绿。
- 判定路由（layer-1）与处置路由（layer-2）分层：layer-1 沿用现役四值 `release`／`spot-check`／`full-audit`／`escalate`（`tools/prm_route.py:54-57` 词表不动，仍由 `rocqwash-prm-route/1` 面产出）；layer-2 即 `DISPATCH_ROUTES`，是本规格新增的 CI 域处置面。两层数据可并入同一 payload，layer-1 语义零改动。
- `gate3`／`gate5` 现状诚实注记：三卡与 SOP §6·H 中无 gate3/gate5 专域判例，路由表草案对应槽位**未铸待补**（§5 不为它们编造行）；词表保留 `gate3`/`gate5` 位，实现轮空行即数据（命中零也是数据，同 `tools/prm_route.py:35`）。

## 4. 未来 CLI 形

### 4.1 查询面契约形（S05 正形，本规格只引用）

```
python -I tools/prm_ci_knowledge.py --symptom <文本> [--phase PH0x] [--gate gateN] [--id CI-K-*] [--limit N] [--out P] [--knowledge FILE] | --selftest
```

`--symptom` 与 `--selftest` 为强制契约面（argparse 互斥条款：缺二者 rc2）；JSON 行输出必带 schema 戳 `rocqwash-ci-knowledge-query/1`。该工具文件尚未落盘（S05 轮实现），本规格不为其任何旗标作实现承诺，仅钉契约形。

### 4.2 扩展面 CLI 草案（本规格提案）

```
python -I tools/prm_ci_route.py --symptom-class <SYMPTOM_CLASSES 之一> [--phase PH0x] [--gate gateN] [--out P] | --selftest
```

- schema 提案名 `rocqwash-prm-ci-route/1`——异于现役四 schema（route/score/pack/ledger）与三新 schema，零碰撞；实现轮冻结。
- argparse choices 直接引用 §3 冻结元组（同 `tools/prm_route.py:156-158` 形）；`--symptom-class` 与 `--selftest` 互斥强制（缺二者 rc2）；`--phase` 省略取 `DEFAULT_PHASE`（文档化默认）。

## 5. 路由表草案（每行一手锚）

layer-2 处置路由草案；「卡」栏 L 号=该卡真实行号。gate 栏为触发关卡；`build`=编译循环面、`verdict`=判绿面。

| 症候类 | 相位 | 关卡 | 处置路由 | 一手锚（卡·L·炉/commit） |
|---|---|---|---|---|
| knowledge-miss | PH0 | — | card-consult | S05 双轴查询契约形（§4.1）；S01 CI-K-* id |
| dep-precheck-miss | PH1 | dep-precheck | local-precheck | 炉 49014783946（6842d85 三依赖件缺）·禁忌 24·DEPPRECHECK 卡 L29/L43 |
| plain-rewrite-qeq | PH2 | build | card-consult | QEQ 卡 L16（setoid_rewrite／unfold 后纯 Z 层 lia/exact·EXIT=0 实证） |
| rewrite-multi-comma | PH2 | build | wordface-fix | QEQ 卡 L17（每改独立 setoid_rewrite 句） |
| paren-period-seq | PH2 | build | wordface-fix | QEQ 卡 L18（分号序或花括号块） |
| scope-stacking | PH2 | build | wordface-fix | QEQ 卡 L19（(0 < ...)%Q 作用域标注） |
| name-shadowing | PH2 | build | wordface-fix | QEQ 卡 L20（forall 类型位写 BinNums.N） |
| qmake-type-slot | PH2 | build | wordface-fix | QEQ 卡 L21（勿传 Z.pos q 进 positive 位） |
| inject-z-type-slot | PH2 | build | wordface-fix | QEQ 卡 L22（勿传 N 项·勿 Z.of_N 套 Z 项） |
| record-brace-missing | PH2 | build | wordface-fix | QEQ 卡 L23（对齐 C0_SetOrderQ 样板） |
| ctor-args-missing | PH2 | build | wordface-fix | QEQ 卡 L24（补全参数位） |
| lia-context-flaky | PH2 | build | wordface-fix | QEQ 卡 L25（重试或显式 N.le_trans 链） |
| qle-carrier-setoid | PH2 | build | card-consult | QEQ 卡 L26＋L43·5e985ab Qle_QleS iff 桥正典→炉 49064485420 |
| z-mul-normalize | PH2 | build | wordface-fix | QEQ 卡 L27（rewrite Z.mul_1_r 归一后 exact） |
| iso-date-literal | PH3 | gate4 | wordface-fix | QEQ 卡 L28/L40·炉 49063764278→0914145（八位规范形） |
| crossgen-vo | PH2 | build | recompile-from-v | QEQ 卡 L29/L41-42（判例②·DEPPRECHECK 卡 L45） |
| gate1-toxic-import | PH3 | gate1 | wordface-fix | 炉 48748313199→bfdcefd（Lra≠Lqa·Require 面入屏）·收官卡 L32 |
| order-registry-residue | PH2 | build | registry-sync | 炉 48755887662→72d9c38·禁忌 23·收官卡 L35 |
| gate7-born-clean | PH3 | gate7 | card-consult | 炉 48764743587→173bbcc·四病型表 QEQ 卡 L16-29 承引·收官卡 L34 |
| gate2-std-surface | PH3 | gate2 | sop-consult | 炉 48863484557→88c7837（点名豁免＋三靶锚硬计＋裸名硬计·双负测）·收官卡 L33 |
| coqchk-argv-debt | PH3 | coqchk | sop-consult | 炉 48805461437→38b90d2（-norec 换岸 ~3.5K/道）·收官卡 L33 |
| soft-reset-diverge | PH4 | — | sop-consult | wave-2 判例⑥·814349d→0914145 五提交全 GPG 线性链·收官卡 L56 |
| stale-json-fakegreen | PH5 | verdict | verdict-three-proof | 炉 48961190884 attempt1 静默亡·收官卡 L54（三验缺一禁判绿） |
| unfated-furnace | PH5 | verdict | red-dispatch | 炉 49058908719·收官卡 L55（取消在飞节约令·runner 腾窗） |
| verdict-trust-gap | PH5 | verdict | sop-consult | 收官卡 L36（run conclusion 不可单凭轻信·绿判三要素齐方判绿） |

- gate3/gate5 槽位：未铸待补（§3 诚实注记），本表不设行。
- 表行构成：`SYMPTOM_CLASSES` 24 项＋表首行 `knowledge-miss`（轴外症候回退行——库面 `route_of` 直调可达，CLI 面被 argparse choices 挡外）＝25 表行；机械检查按此集等式断言（§9 项3）。
- S3（源面词面）／S4（新件定向提取扫雷＋DEP-PRECHECK 行注）入路由的落点：S4 行注已由 dep-precheck-miss 行承载（CI_Set.md L40）；S3 词面族并入 gate1-toxic-import／iso-date-literal 行的 wordface-fix 处置。
- 知识注入默认动作：工作流第零步（PH0）先查后动——本规格与 S08 指南/S13 相位轴同向；实现轮后 `--phase PH0` 行使任何症候查询先于落刀。

## 6. 契约同构与 --selftest 冻结向量组

**rc 族**（同构 PRM 四旧面，实现轮照抄）：
- `0`＝路由是数据（命中为零也是数据·同 `tools/prm_route.py:35`）；
- `2`＝usage error（argparse 互斥条款：`--symptom-class` 与 `--selftest` 缺一即 rc2·同 `tools/prm_route.py:164-165`）；
- `9`＝坏输入 fail-loud：stderr 点名且不写 `--out`（同 `tools/prm_score.py:48-51` 与 `_red_fail` `tools/prm_score.py:258-262`）；
- `1`＝selftest red（同 `tools/prm_ledger.py:33`「1 selftest red」）。

**--selftest 冻结向量组**（实现轮的最小完备组；同 `tools/prm_route.py:100-149`「每格断言一次＋覆盖完备性」纪律，单行 `PASS`/`RED` 收口）：

```
# (symptom_class, phase, gate, expected_route)
("dep-precheck-miss", "PH1", "dep-precheck", "local-precheck"),
("plain-rewrite-qeq", "PH2", "build", "card-consult"),
("iso-date-literal", "PH3", "gate4", "wordface-fix"),
("crossgen-vo",       "PH2", None,   "recompile-from-v"),
("order-registry-residue", "PH2", None, "registry-sync"),
("soft-reset-diverge", "PH4", None, "sop-consult"),
("gate7-born-clean",  "PH3", "gate7", "card-consult"),
("stale-json-fakegreen", "PH5", "verdict", "verdict-three-proof"),
("unfated-furnace",   "PH5", "verdict", "red-dispatch"),
("verdict-trust-gap", "PH5", "verdict", "sop-consult"),
```

外加三项断言：①默认相位——`--phase` 省略时 `name-shadowing` 行按 `DEFAULT_PHASE="PH2"` 命中 wordface-fix（同 `tools/prm_route.py:130-131` MED 默认纪律）；②覆盖完备性——向量组触达 `DISPATCH_ROUTES` 全部八值（同 `tools/prm_route.py:134-139` reachable 断言形）；③CLI 面——端到端一跑带 `--out` 落盘并回读校 schema 戳（同 `tools/prm_route.py:142-146`）。

## 7. 兼容性与冻结面清单

| 冻结面 | 处置 | 依据 |
|---|---|---|
| `docs/route-table-v2.md` | frozen head 不动（skill_query 症状→席表·S1-S13） | 本规格 §1 非目标 2 |
| PRM 四旧面 `prm_pack/prm_score/prm_route/prm_ledger.py` | 源码零改动 | 契约②向后兼容 |
| `tools/mcp_server.py` | 零改动·roster=78 不动（SELFTEST_ROSTER_COUNT=78） | skill_query 不注册 |
| `tests/run_tests.sh`＋`tests/README.md` | 零改动（回归套件独立可跑；roster 集成缓议——并入须同步计数且被 doc_lint check 2 钉死） | 契约② |
| `METRIC_RUBRIC = "R-PRM-1.0"` | 原值不动（`tools/prm_score.py:83`） | 新 rubric 名 `R-PRM-CI-1.0` 归 S11 |
| `CHANGELOG.md`/`CHANGELOG.md.zh.md` | 本规格不触碰（S15 专席 Keep-a-Changelog `[Unreleased]` 追加） | 契约② |
| 三新 schema | 本规格不占用；扩展面提案名 `rocqwash-prm-ci-route/1` 与七名零碰撞 | 契约④ |

## 8. SOURCES（源路径＋贡献域；只读引用，不入典拷贝正文）

| 源 | 贡献域 |
|---|---|
| `D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md` | SYMPTOM_CLASSES 14 病型行（L16-29）＋wave-2 四判例（L38-43） |
| `D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md` | 五关判例（L31-36）＋七舞链/十二炉谱（L19-29/L40-48） |
| `D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md` | 闭包五律（L42-47）＋落岸四步＋异代 .vo 律 |
| `C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md`（v2.18） | §6·H 判例 1-8＋§4 禁忌 23/24 |
| `D:/CI/CI_Set.md`（v1.11） | 现役基线锚（L1）＋S3/S4 行注与关卡行（L38-44）＋现役注一/二/三（L40-44）＋四·D 收官二波增量（L88-110） |
| `D:/ComplexAnalysis/rocqwash/tools/prm_route.py`／`prm_score.py`／`prm_ledger.py` | 契约同构正源（schema 置顶/rc 族/selftest 纪律；行号见 §3/§6 引注） |
| `attn/10-任务包-外发/外发任务包-祖光照-ZT17-收口冲刺滚动波-20261210/00-正本必读/构造性约束.txt` | #4 细则（L19「NO Prop leakage」实读）——本规格为 md 面，无 Prop 面，记录约束在卷 |

## 9. 结构自验（铸稿时执行）

本稿为 md 规格面，无 python `--selftest`；结构自验四项于铸稿时执行并如实记录：
1. **锚行号存在性**：§5 每行「卡·L」引用的行号落在对应卡文件真实行数内；
2. **引文逐字**：本稿对外的逐字引文（§2/§3 注记）与源文件对应行子串级一致；
3. **词表可解析**：§3 四元组块可被 python 字面量解析且 SYMPTOM_CLASSES 与 §5 表行一一对；
4. **日期形普查**：全稿零 ISO 破折日期形（八位形的破折变体零命中——正形一律八位）。

自验结果（铸稿实测，20261213）：①三卡内容行数 wc -l 口径 QEQ=56/FINALCERT=67/DEPPRECHECK=51，§5/§2 引用行号全部在界且经 `grep -n` 逐条复核（表头 L14·首数据行 L16·三要素 L36·模拟律 L43 等）；②③④由同席自验脚本实测通过，逐字引文另录 `attn/_prm/upg_12_spec.json` evidence（pack 面按行复验）。
