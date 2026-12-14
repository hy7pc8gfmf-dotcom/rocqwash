# R-PRM-CI-1.0 · rubric 草案（中文原稿存档）

> 文档性质：CI 域 rubric（R-PRM-CI-1.0）草案的中文原稿存档·同席 sibling（英文正稿 `rubric-r-prm-ci-1.0-draft.md` 归同族他席·本稿为中文原稿·两稿同源同锚）。
> 铸稿席位：实现席15（PRM-CI 升级蓝图 24 文件·本席恰此一文件）·铸稿日期：20261213（八位形·全文自守零 ISO 破折日期字面）。
> 状态：**draft（草案·候盲判校准）**——判分语义（§四）为草案级定义，须经 pack→盲判→route→score→ledger 回灌范式（判例⑩）校准后方可晋升正典版本。
> 事实基线锚：新全绿正典 head **0914145**·run **49064485420** attempt1 全航道 SUCCESS·**1396 模块 COQCHK_ALL_PASS**·gate2 CLEAN·gate7 19/19 clean·gate4 FAIL=0（CI_Set.md L1·DEPPRECHECK 卡 L31 实读）。
> 写就时盘面实勘：`ls docs/` 与 rubric 模式匹配零命中——本文件与英文 sibling 写就时均未在盘，本稿独立自权威源写成；跨文件接口一律记拟挂接（§九）不冒称已存在。

## SOURCES（权威源·只读引用不入典拷贝正文）

| # | 源 | 路径 | 贡献域 |
|---|---|---|---|
| S1 | 病型族卡 | D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md | 病型轴全谱（L12-29）＋wave-2 四判例（L38-43）＋洋葱工艺（L51-56）＋侧车账（L45-49） |
| S2 | 收官役卡 | D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md | 七舞（L7-17）七炉（L19-29）＋五关判例（L31-36）＋wave-2 十判例（L50-62）＋判层铁律（L61-65） |
| S3 | 闭包卡 | D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md | DEP-PRECHECK 五律（L42-47）＋推岸前三问（L49）＋反例七型（L34-41）＋一手证据（L28-32） |
| S4 | SOP | C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md（v2.18） | §6·H 判例（L436-447）＋§4 禁忌 14/16（L280/L282）＋禁忌 20-24（L286-290） |
| S5 | 基线卷 | D:/CI/CI_Set.md | L1 基线锚＋L40-44 关卡行与现役注一二三＋四·D 十二炉全谱与 14 病型行核实（旧口径 16 废） |
| S6 | PRM score 面 | D:/ComplexAnalysis/rocqwash/tools/prm_score.py | L82-91：SCHEMA／METRIC_RUBRIC 判词与等级冻结词表（本会话 sed 实读） |
| S7 | PRM pack 面 | D:/ComplexAnalysis/rocqwash/tools/prm_pack.py | L128-142：SCHEMA／DRIFT_WINDOW=3／FACET_FIELDS／SPEC_TOP_KEYS／必填键（本会话 sed 实读） |
| S8 | 校准台账 | D:/ComplexAnalysis/rocqwash/docs/prm-calibration-ledger.jsonl | 前 3 行：rubric_ver 沿革 R-PRM-1.0→1.1→1.2＋假绿判例面（本会话 head 实读） |

## 一、定名与口径

- rubric 名：**R-PRM-CI-1.0**（CI 域独立 rubric 名·草案）。现役 score 面口径戳 `METRIC_RUBRIC`＝R-PRM-1.0（S6 L83）**原值不动**——CI 域 rubric 是下版本供给，不替换现役口径戳。
- 版本语义承台账沿革：R-PRM-1.0（行 1·not-admitted）→R-PRM-1.1（行 2·not-admitted）→R-PRM-1.2（行 3·pending）——rubric 版本以「盲判校准轮」晋升（S8 前 3 行实读），本稿同法：R-PRM-CI-1.0 先草案后校准。
- 判分对象：CI 域判例包／修复工作包——一包＝一轮修复叙事或一条判例回灌（判例⑩范式·S2 L60）。
- pack 面接口（S7 L128-142 实读）：spec 必填键 action／evidence／evidence_md5；引文逐行咬合窗 DRIFT_WINDOW=3；判分四面 FACET_FIELDS＝wound_closed／gates_delta／ledger_delta／artifact_delta；逻辑名禁路径分隔符（绝对路径走 resolve 映射）。

## 二、判分轴

### 2.1 相位轴（PH00-PH06·CI 工作全流程七相位）

| 相位 | 名 | 覆盖工作 | 本稿律条 |
|---|---|---|---|
| PH00 | 事实锚核 | 基线/炉号/commit/裁决号取证对账 | 无专条——锚纪律全相位居高（红线一·CI-R-23 锚要） |
| PH01 | 依赖闭包预检 | 推岸前递归 Require 闭包走查与移植面 | CI-R-05·CI-R-06·CI-R-10 |
| PH02 | 词面与注册面预修 | gate1 毒词/gate4 词面形/双册注册/R 锚 | CI-R-01·CI-R-02·CI-R-03·CI-R-04 |
| PH03 | 编译循环修复 | 洋葱剥离·病型对表修·载体桥·慢路与批诊断 | CI-R-07·CI-R-11·CI-R-12·CI-R-13·CI-R-14·CI-R-15 |
| PH04 | 认证道走查 | gate7 提取面/gate2 摘要面/coqchk 车道 | CI-R-18·CI-R-19·CI-R-20 |
| PH05 | 绿判收官落岸 | 落岸四步·侧车·绿判三要素·假绿三验 | CI-R-08·CI-R-09·CI-R-16·CI-R-17 |
| PH06 | 回灌与整流 | 判例回灌·软复位整合·在飞节律 | CI-R-21·CI-R-22·CI-R-23 |

### 2.2 病型轴（Qeq＝Z 层等式定义病根族）

病根定谳：stdlib Qeq x y delta 展开为 Z 子式（Qnum x 乘 QDen y 等于 Qnum y 乘 QDen x），plain rewrite H 按 Z 子式搜索目标、任何 Q 层目标必空（S1 L8-10）。
病型→修法对照总表现役 **14 病型行**（S1 L12-29·本会话逐行实数；CI_Set.md 四·D 同数核实并记「旧口径 16 废」），按族归并五群：

| 族 | 病型（S1 行号） | 修法要点 |
|---|---|---|
| 改写病族 | plain rewrite 咬 Qeq 引理（L16）·多元逗号序逐个炸（L17）·Z 层乘 1 与既有引理不同型（L27） | setoid_rewrite 走集合体／每改独立句／Z.mul_1_r 归一后 exact |
| 作用域遮蔽族 | N/Q 作用域叠加（L19）·参数名遮蔽 BinNums.N（L20）·Qmake positive 位（L21）·inject_Z 型位（L22） | Q 比较作用域标注／forall 类型位写 BinNums.N／勿 Z 项进 positive 位／勿 N 项进 Z 桥 |
| 构造面族 | Record 末字段缺右括号（L23）·mkXxx 构造子缺参（L24） | 对齐 C0_SetOrderQ 样板以右括号句点收口／补全参数位 |
| 载体桥族 | QleS 载体 setoid 屏障（L26）·goalNle2 lia 上下文敏感偶发（L25） | 先展开 Qle 走纯 Qle 层＋iff 桥（CI-R-13）／重试或显式传递链替代 |
| 收官面族 | ISO 破折日期戳词面（L28）·跨代 .vo 链接报 inconsistent assumptions（L29） | .v 词面日期一律八位形（CI-R-02）·从 .v 源对本树重编即解（CI-R-07） |

wave-2 增补四判例（S1 L38-43）：ISO 破折日期戳同落禁忌（L40）／异代 .vo 律（L41）／star_disc 移植范式（L42）／Qle_QleS iff 桥正典（L43）。

### 2.3 关卡轴（航道关卡→拦截层→修复相位）

| 关卡 | 拦截层 | 修复相位 | 律条挂接 |
|---|---|---|---|
| DEP-PRECHECK | 依赖闭包（环前秒级 fail-fast） | PH01 | CI-R-05·CI-R-06 |
| gate1 | 词面 Require 面（毒 token） | PH02 | CI-R-01 |
| gate4 | 注释屏词面 | PH02 | CI-R-02 |
| BUILD | 注册双册 | PH02 | CI-R-03 |
| gate6 | 语句面 Prop 普查（零 Prop 泄露铁律） | PH02 | 承引无专条——S4 L287 禁忌 21·S5 L4 |
| gate7 | 提取面 born-clean | PH04 | CI-R-20 |
| gate2 | coqchk 摘要面 | PH04 | CI-R-18 |

## 三、律条总表（CI-R-01 至 CI-R-23·恰 23 数据行）

| 律号 | 律名 | 相位 | 正形（G1 依据） | 反例（G3 依据） | 一手锚 | 源 |
|---|---|---|---|---|---|---|
| CI-R-01 | gate1 毒词 import 面律 | PH02 | Lra 不等于 Lqa 一字差——Lra 拖经典实数层进构造性 Set 树＝毒词·Lqa 方是 Q 层 lra 正源；零 lra 调用的文件也不豁免（import 词面即入屏）；born-clean 词面巡检必含 Require 面 | 补 import 时把 Lra 当 Q 层正源 | 炉 48748313199·修复 bfdcefd | S2 L23·L32；S4 L438 |
| CI-R-02 | gate4 词面形律 | PH02 | 五字段英文标签一律句点形；注释面日期禁八位字面（20 打头八连数）亦禁 ISO 破折形（YYYY-MM-DD 连字）——两形同落 20 词面；叙述性承认词禁黑名单原词（Admitted 系改 Postulated 系·hypothesis 改 premise） | 冒号形标签／注释面写任何形日期字面／叙述用承认式原词 | 炉 48751981715·修复 896aa0b；炉 49063764278·修复 0914145 | S4 L286·L445；S1 L28；S2 L24·L47 |
| CI-R-03 | 退役双册同步律 | PH02 | 模块退役（归档/删除 .v）必须同提交删 order.txt 行＋_CoqProject 裸基名行 | 只删 .v 不删双册行——注册行残留＝BUILD-FAIL 编译循环收官步引爆 | 炉 48755887662（28 分钟绿推进后一行残留毙炉）·修复 72d9c38 | S4 L289·L441；S2 L25·L35 |
| CI-R-04 | R 锚号跨代复用房规 | PH02 | R 锚号跨代复用合法（176 重号在册）——S1 审计判据＝查整行重复非 R 号 | 以 R 号重号报错当病 | 6842d85 certs 五叶 R452-R456 插册成例 | S2 L57；S3 L40 |
| CI-R-05 | 推岸前本地 DEP-PRECHECK 模拟律 | PH01 | 凡供给/移植/跨会话批量推岸（新件带依赖闭包落位）·推前本地 coqdep 递归闭包走查零缺才准推；与禁忌 22 分工——22 管跨线交付四闸预跑·24 管推岸闭包走查·两查并存不可互替 | 按件清单推岸不跑 Require 闭包走查——漏依赖件本体＝CI coqdep 预检第一步即毙·白烧一炉 | 炉 49014783946（6842d85 三依赖件缺）·修复 9d3535c | S4 L290；S2 L51；S3 L29·L43 |
| CI-R-06 | 递归闭包走查法 | PH01 | python glob＋正则提 Require 面→逐件递归展开到底→源优先序 Main 仓 Live＞落岸准备区＞zt 回传沙箱→逐件判树内已有/需落岸；禁一层截断·禁凭清单直觉收窄 | 闭包走查只看直接 Require 一层就放行（carriers 链 7 层深·浅走查必漏） | carriers 链 7 层深·全闭包 19 件落岸方放行·落岸代表 9d3535c | S3 L36·L44；S2 L51 |
| CI-R-07 | 异代 .vo 律 | PH03 | 预编 .vo 是编译世界产物不是源码——跨树携带必带代差；makes inconsistent assumptions＝异代铁证·唯一解＝从 .v 对本树重编·禁外来 .vo 混本树缓存 | 供给会话预编 .vo 直接挂本树缓存·假红误判成源码病往语句债方向白磨 | h2_pibind_cast 对 C0_SetOrderQ 判例（S1 L29） | S1 L29·L41-42；S2 L52；S3 L45 |
| CI-R-08 | 落岸四步 | PH05 | ①verbatim 逐字落位（禁改词面）②拓扑插册 R 锚（order.txt 拓扑位插入＋R 锚行）③coprj（_CoqProject 裸基名行同提交登记）④自底向上炉验（叶→干→顶·重闭包件显式长帽） | 落岸缺步——漏插册或漏 coprj 行＝BUILD 收官步引爆（承 CI-R-03） | 9d3535c 闭包落岸 10 件＋order.txt 增 10 行 | S3 L46 |
| CI-R-09 | 侧车随绿随落 | PH05 | 每件炉验绿即写双词元闭包指纹侧车 _X.vobuild.md5（own-md5＋coqdep 树内依赖闭包摘要）——随绿随落不后补·信任缓存链路即时闭合 | 侧车后补批写——绿件不随绿落侧车＝信任缓存面裸奔 | 实测覆盖 1354 .vo 对 1355 侧车无缺漏（20261211 实测） | S3 L47；S1 L45-49 |
| CI-R-10 | star_disc 移植范式 | PH01 | 跨世代移植用 verbatim 摘块整段搬运·勿手抄转写；漏项靠迭代编译揪出 | 手抄转写漏摘（count_lt_word_eq 漏摘经编译逐轮暴露补齐） | 炉 49058908719 ShadowKit 缺 star_disc·修复 5e985ab | S1 L42；S2 L46 |
| CI-R-11 | 洋葱剥离循环 | PH03 | CI 爆红文件＝落岸时从未编译的尾部质量——每轮：编译→读日志→只修当前报错这一个错→再编译；同族病 grep 全文件一次修净；千行级未编译尾段预期 10-20 层 | 一轮同修多个错·或同族病逐个零敲 | fixchain12-20 实证（pn5fs 17 层/pn2ch 12 层/champ 8 层） | S1 L31-36·L51-56 |
| CI-R-12 | 病型对表落修 | PH03 | 命中病根族先查 14 病型行对照表逐型落修（改写/作用域遮蔽/构造面/载体桥/收官面五群·全部 EXIT=0 实证） | 不查表裸修·或把异代 .vo 隔层假红当词面病磨 | 14 病型行对照总表 | S1 L12-29；S5 四·D |
| CI-R-13 | Qle_QleS iff 桥正典 | PH03 | unfold Qle 在 Coq 9.3 不展开（投影体不 delta）——Qle 目标收 QleS 载体走命名引理＋destruct eqn＋负向 proj2 Qle_bool_iff＋discriminate；命名引理非 tactic·消费者在 term 位 apply | 在 QleS 载体目标上直接 setoid_rewrite（无 relation 实例可合成） | 5e985ab C0_ShadowKit 正典桥 | S1 L26·L43；S2 L59 |
| CI-R-14 | 批处理诊断先于逐发 | PH03 | 新叶约 40 行以上或含 3 引理以上→先把探针全文经 coqtop 批处理一遍报出每个剩余引理首个失败 tactic→一次性修完再落正式编译 | 逐发编译每轮只暴露下一个错＝O(n) 轮 | S10 专票 S5 首叶 16 发探针红判例 | S4 L282 |
| CI-R-15 | 内核慢路 vm_compute 律 | PH03 | 计算型谓词的等 true 引理证明体一律 vm_compute 后 reflexivity·禁 pose proof+unfold+apply 拆解链（内核比 vm 慢 10-100 倍） | 拆解链把整列表塞进内核求值器慢路（33 秒活被磨成 500+ CPU 秒） | R2 复现实证（a=31s/b=175s 合法预算） | S4 L280 |
| CI-R-16 | 绿判收官三要素 | PH05 | run 号＋conclusion＋COQCHK_ALL_PASS 三要素齐方判绿；run conclusion 不可单凭轻信 | 缺任一要素判绿·或单凭 run conclusion 判绿 | 炉 48909423361 SUCCESS（88c7837）·炉 49064485420 SUCCESS（0914145） | S2 L6·L36 |
| CI-R-17 | 陈旧 json 假绿三验 | PH05 | verdict 判读三验缺一禁判绿：①全新 json 路径（轮次/时戳命名·禁固定路径复用）②EXIT 真取（无管道）③EXIT 与 verdict 字段双验咬合 | 重定向吞崩溃＋复用旧 json 路径＝verdict 读上一轮＝旧 json 假绿 | 炉 48961190884 attempt1 build 静默亡 | S2 L44·L54；S4 L446 |
| CI-R-18 | gate2 std-surface 校准 | PH04 | 点名豁免＋三靶锚（TARGET_AXIOMS）硬计＋裸名硬计——树名裸（空根）与 stdlib 点名结构性可分；豁免类改动必须附三测（真日志 CLEAN＋注入裸名必爆＋注入三靶必爆）才准入树 | stdlib 点名当树名 axiom 处置（不看就 DIRTY 满屏） | 炉 48863484557 DIRTY 260→修复 88c7837→炉 48909423361 CLEAN | S2 L17·L28·L33；S5 L43 |
| CI-R-19 | coqchk 车道 -norec 换岸 | PH04 | -admit 全树名单随树生长越 Windows 32K CreateProcess 帽——-norec（check module·deps admitted）等覆盖零量级 argv（约 3.5K/道） | -admit 名单线性追加（十道 spawn 拒·fail=1） | 炉 48805461437 spawn 拒·修复 38b90d2 | S2 L16·L27·L33；S5 L42 |
| CI-R-20 | gate7 born-clean 四病型与显式长帽 | PH04 | 四病型族（外引理 coerce／证词整体 coerce／Prop 面缺名 reface／类型首 match 换岸）逐型对表清零；重闭包件分档帽过紧→显式 --timeout 900 长帽重读 | born-clean 件只修陈述面不修提取面（magic 回魂）·重闭包件沿用 240s 分档帽误红 | 炉 48764743587（145 magic＋1 missing 清零·修复 173bbcc）·正典炉 49064485420 gate7 19/19 clean | S2 L15·L26·L34·L58；S5 L44 |
| CI-R-21 | 取消在飞 CI 节约令 | PH06 | 注定红炉即断·runner 腾窗——与白皮书并发覆盖律互补（彼管自动 cancel-in-progress 档形·此管用户令显式取消已定谳必红的在飞炉） | 注定红炉挂着不取消·烧满全程霸 runner 窗 | 炉 49058908719 用户节约令 | S2 L46·L55；S3 L38 |
| CI-R-22 | 软复位整合流 | PH06 | 并行会话已推岸后本地整合标准式＝git reset --soft origin/main→重 stage 净增量→线性提交；本波五提交全 GPG 线性链即成例 | merge/rebase 拉叉·硬复位弃劳动 | 814349d→0914145 五提交全 GPG 线性链 | S2 L56；S4 L447 |
| CI-R-23 | 判例回灌锚纪律 | PH06 | 役毕判例以 PRM 嵌入工作流回灌技术文档（pack→盲判→route→score→ledger 全链）；判例必须带一手锚（炉号/commit/裁决号）；机械标签用 python 断言非中文 grep | 无锚判例回灌·中文 grep 当机械断言 | PRM 台账 rocqwash docs 已四域 admitted | S2 L60 |

## 四、等级与判词（草案级语义·候盲判校准）

| 等级 | 语义（CI 域草案定义） | 准入 |
|---|---|---|
| G1 | 全锚绿·可收口 | 命中律条正形＋一手锚齐（炉号/commit/裁决号至少其一实勘）＋绿判类判词三要素齐 |
| G2 | 带条件过·须补锚复验 | 方向与正形复述实·缺锚至多一或词面漂移属形差非实差 |
| G3 | 不足·打回 | 无锚/锚不实/反例当正形/触发任一红线（§五） |

判词词表（沿用 score 面冻结词表·S6 L84-88 实读）：**MATCH／MISMATCH／INSUFFICIENT／SEAT-FAILED**——MATCH＝包内判定与律条正形一致；MISMATCH＝与律条相违；INSUFFICIENT＝证据不足；SEAT-FAILED＝判分席自身失败。
等级映射（草案）：G1 对 MATCH·G2 对 MATCH 附条件注·G3 对 MISMATCH；证据不足一律 INSUFFICIENT 不强判。
假绿纪律：false_green 是最高级判分错——承台账行 1 判例（rubric_ver R-PRM-1.0·false_green=2·note「首轮基线：假绿两发归零申报包设计伤（L2 裁定）」·S8 行 1 实读），CI 域沿承：判 G3 并点名设计伤。

## 五、红线（任一触发即 G3·恰 7 数据行）

| 红线 | 内容 | 依据锚 |
|---|---|---|
| 红线一 | 伪锚：引用炉号/commit/裁决号在权威源对不上 | 判例⑩锚纪律（S2 L60） |
| 红线二 | 假绿三验缺一（复用旧 json 路径／EXIT 经管道／verdict 未与 EXIT 咬合） | 判例④（S2 L54；S4 L446） |
| 红线三 | 绿判缺三要素任一（run 号/conclusion/COQCHK_ALL_PASS） | S2 L36 |
| 红线四 | 基线失锚：把退役基线（88c7837/0d75450）当现役引用 | S2 L37·L65（现役＝0914145） |
| 红线五 | 异代 .vo 假红当源码病磨语句债 | 判例②（S1 L29·L52；S3 L45） |
| 红线六 | R 锚号重号当病报 | 判例⑦（S2 L57；S3 L40） |
| 红线七 | 注定红炉空磨不取消 | 判例⑤（S2 L55；S3 L38） |

## 六、判层规则

- 红判先分内容红/尾部红再落刀（S2 L36）；内容红按关分层落刀：gate1 词面／gate4 注释屏／BUILD 注册双册／gate7 提取面／gate2 摘要面（S2 L65·关卡→相位映射见 2.3）。
- 绿判三要素齐方判绿：run 号＋conclusion＋COQCHK_ALL_PASS（S2 L36·S2 L6）。
- 换岸类基建改动的认证面副作用用三靶锚三测护住——无三测不入树（S2 L65·L33）。
- 基线换代后旧基线退役不回流——现役＝0914145·88c7837 与 0d75450 均为退役基线只作历史锚（S2 L37·L65）。
- 判例必须带一手锚（炉号/commit/裁决号）；机械标签用 python 断言非中文 grep（S2 L60）。

## 七、事实锚谱（十二炉全谱·rubric 校准向量·恰 12 数据行）

| 波 | 炉 | 炉号 | 判 | 修复提交 |
|---|---|---|---|---|
| wave-1 | 一 | 48748313199 | gate1 HIT 毒词 Lra | bfdcefd |
| wave-1 | 二 | 48751981715 | gate4 词面 FAIL=4 | 896aa0b |
| wave-1 | 三 | 48755887662 | BUILD 收官步引爆 order 残行 | 72d9c38 |
| wave-1 | 四 | 48764743587 | gate7 born-clean 8 件 | 173bbcc |
| wave-1 | 五 | 48805461437 | coqchk argv 债 spawn 拒 | 38b90d2 |
| wave-1 | 六 | 48863484557 | gate2 DIRTY 260 std-surface | 88c7837 |
| wave-1 | 七 | 48909423361 | SUCCESS（基线 88c7837·后被换代） | — |
| wave-2 | 八 | 48961190884 | attempt1 build 静默亡→attempt2 SUCCESS | 814349d |
| wave-2 | 九 | 49014783946 | DEP-PRECHECK 毙（三依赖件缺） | 9d3535c |
| wave-2 | 十 | 49058908719 | ShadowKit 缺 star_disc（取消节约） | 5e985ab |
| wave-2 | 十一 | 49063764278 | gate4 ISO 破折日期戳 FAIL | 0914145 |
| wave-2 | 十二 | 49064485420 | SUCCESS（现役正典基线 0914145·1396 模块） | — |

- 七舞链（wave-1）：dd2261a→bfdcefd→896aa0b→72d9c38→173bbcc→38b90d2→88c7837（S2 L11-17·每舞一提交一炉号）。
- wave-2 提交链：814349d→6842d85→9d3535c→5e985ab→0914145 全 GPG 线性链（S2 L39·S3 L31）。
- 基线换代：0d75450→88c7837→0914145（S2 L37·退役基线不回流）。

## 八、结构自验清单（数据面结构校验·INV-1 至 INV-10）

本文件是 md 数据面，无 CLI 自检面；结构自验＝python -I 内联断言（机械标签用 python 断言非中文 grep·CI-R-23 同律）：

- INV-1：H1 含「R-PRM-CI-1.0」与「中文原稿存档」。
- INV-2：SOURCES 表恰 8 数据行（S1-S8 齐三卡＋SOP＋基线卷＋双 PRM 面＋台账）。
- INV-3：律条总表数据行恰 23·律号 CI-R-01 至 CI-R-23 连号无缺。
- INV-4：相位轴表恰 7 数据行（PH00-PH06）。
- INV-5：红线表恰 7 数据行。
- INV-6：十二炉表数据行恰 12·十二炉号全在卷。
- INV-7：七舞 7 短 SHA＋wave-2 链 5 短 SHA 全 12 个在卷。
- INV-8：判词四词与等级三词（G1/G2/G3）在卷。
- INV-9：全文零 ISO 破折日期字面（YYYY-MM-DD 连字形零命中·八位形自守）。
- INV-10：现役口径不越位——含 METRIC_RUBRIC 表述且明「原值不动」。

## 九、拟挂接接口（写就时均未在盘·不冒称已存在）

- 英文 sibling：docs/rubric-r-prm-ci-1.0-draft.md（同族他席·ls 实证未在盘）。
- 知识面三 schema 与查询面 CLI：rocqwash-ci-knowledge/1·rocqwash-ci-knowledge-query/1·rocqwash-ci-gate-crosswalk/1 与 tools/prm_ci_knowledge.py（他席域·蓝图拟名）。
- 定稿流程：本草案→pack 范例→盲判→route→score→ledger 回灌（判例⑩·S2 L60）→校准后晋 R-PRM-CI-1.0 正典版本。
- run_tests.sh 回归集成缓议：roster 78 不动·并入需同步 run_tests.sh 与 tests/README.md 计数（他席域·后续轮）。
