---
name: cw-leafification
description: ConstructiveWorld heavy-artifact identification and leafification SOP for Rocq/Coq .v files — when to split, where to cut, how to gate each leaf, and what to do when a leaf stays red. Use whenever a .v file grinds compile or gate loops across hours/generations, a monolith needs splitting into independently compilable leaves, a split leaf still fails (re-split vs Z-bypass decision), proof statements keep hitting the same tactic walls, green leaves keep getting rewritten, or a split campaign wastes tokens re-verifying — even if the user only says 拆分/叶子化/重件/干磨/还是红/又没过.
---

# cw-leafification — 重件识别与叶子化拆分 SOP

**正典单源**：《重件识别与叶子化拆分技术规程 v2.2》`D:\ComplexAnalysis\knowledge\docs\重件识别与叶子化拆分技术规程-v2.0-20261205.md`（本文=操作核蒸馏；细节/案例/诚实边界一律以规程为准）。伴生正典：公共数据文档（红线/四证阶梯/语域/分诊正典）`attn\跨线资产\分析与工单\公共数据文档-纯构造红线与语域与分诊正典-20261205.md`。
**20261212 收官役回灌：§3 退役双册律＋§7 速查行（炉 48755887662 锚）**——与 cw-ci-sop v2.17 §4 禁忌 23 同源。
**20261213 收官二波回灌：§4 DEP-PRECHECK 闭包预检法（炉 49014783946 锚·递归 glob+正则·源优先序·carriers 链 7 层深）**。

**第零步（动手前强制）**：①Read 载入本技能所指规程 §1-§3、§7；②Read 公共数据文档全文；③首回复申报『第零步：已载 cw-leafification + 已读公共数据』。缺申报＝产出按废票处理。

## 1. 重件识别（八判据速查·任两条成立或单条确诊即处置）

| # | 判据 | 确诊线 |
| --- | --- | --- |
| 1 尺度 | ≥120KB 或 ≥2500 行必拆；≥80KB/2000 行筛判 | 尺度是初筛不是终判——低尺度文件凭深度/接力史照样判重（qwall_cp89 718 行判重先例） |
| 2 时间 | monolithic 全编 >10 分钟/轮；单叶 >5 分钟/轮；单命令 >2 分钟红线 | 长时间无输出≠死——先验编译活性（判死双检，见 §7） |
| 3 深度 | 未编译域行数硬深度（一次进门闸吐数百行错串）；错误地理学行号逐层前移＝串行消费链 | |
| 4 接力 | 门闸史 ≥3 代或累计 ≥50 轮＝文件是瓶颈非战术 | 新席 ≤10 轮到绿＝接力有效 |
| 5 输出超限 | 修复处方超单次回复上限＝确定性死 | 处方只能逐叶开 |
| 6 僵死 | running 但 token 冻结＋盘面静默 | 与编译等待区分：后者 token 仍推进/有编译进程 |
| 7 会话级资源 | 单席 >30M tokens，或独占 >2h 且盘面推进 ≤2 叶；cached_steps=0＝分派序列断链征兆 | 处置＝并行化或换席，非继续磨 |
| 8 陈述形态墙 | **同一墙族跨 ≥2 代复发**（重件不止编译重件） | 按原层继续磨/换战术/加帽＝全禁；直接进 §2 决策树第 1 步 |

### 1.1 算法类重件边界（拆叶前必过的一刀·20261213 新立）

**症状**：慢点集中在单一运算的数学结构上（余项表/大整数位宽随 n 指数级膨胀——如幂级数长除 Z 炸 14k 位、vm_compute 重算族）。

**裁定**：这是**算法选择问题**，不是实现病——拆叶/提拎/温控全治标，叶子拆得再细也带着同一个慢算法。

**处方**：先算法换道（例：幂级数除法长除→线性递推 c_j=(a_j−Σb_i·c_{j−i})/b₀·Fraction 域 max 8 位·缩数 ~1750×＋提速 ~100×·三 bite 机验 PASS——正典《技术文档-幂级数除法线性递推与二项式闭式-20261213》attn\跨线资产\分析与工单\）；换道不可行再回拆叶序。


## 2. 拆绕决策树（一叶仍红的判定序·每步只判一是非）

1. **墙跨代复发？** → **绕**：派工方改层裁决（降层/换载体），禁再派代理轮次硬磨。Z 绕道工作形：改层前**必读上游规格原文的本意层**——常有现成低层正形（判例：C1_03 六定理四代撞 Qpower/±eps/Qle 三墙 → 改铸 Z 层：零游程精确恒等式 `A_{s+L} = b^L·A_s`、满游程几何和 `+(b^L−1)`、`Z.pow_lt_mono_r` 反证、`Z.leb` 承载结论、μ-消费推论迁实例叶；叶内附英文 deviation note）。定性=回归规格本意，非降格。
2. **负载集中一段？** → **再拆**：重段独叶＋轻段并簇（负载切分，非行数均分）；孙子叶 `X_sub1…`，注册面随迁；逐字搬运/正典名审计/行号锚对孙子叶全部重跑。
3. **分诊正典六条＋升级阀未尽？** → 按帽（3 轮）再一轮，每轮必报三要素：失败语句＋目标片段＋动用战术。
4. **已尽** → 派工方接手出配方：**设计前置律——开放数学缺口不进门闸轮**（语句＋引理链＋关键战术，数值处 Python Fraction 机验），配方随任务单下发；无配方不铸造。同叶重铸同一 run 链内限一次。

## 3. 叶面化三律与切分执行

- **律一·禁薄壳**：每叶承载真实定义＋引理主体。机械判据：删去该叶后全链是否丢失实体——丢实体＝内容叶，不丢＝壳。Require Export 转发他叶**真实体**＝合法导出链。
- **律二·自带头部**：五字段英文 ≤25 行（Purpose / Source 原件行段 / Depends / Gate status / Custodian）。
- **律三·可并行**：依赖最小化；共享辅助收进真实基础叶；**Stdlib-only 基础叶与全部叶无条件并行**。先画依赖图再承诺并行（线性链并行无收益）。
- **切分刀落依赖图，不落章节目录**：章节呈现序≠编译依赖序（两图都画）；切分边界与逐叶验收锚用**规格书语句行号**（正典名锚）；兄弟无边检查必做。
- **片数参考带**：4-8 片 × 每片 80-500 行；片数服从依赖层不服从总行数。
- **逐字搬运铁律**：现行盘态逐字搬运（含全部修复），只许变文件归属与 Require 声明——伤情归因的证明力建立在逐字上。受控改写变体（KB70 slim 形）采用前提＝等价件先独立认证＋语句面 diff 断言守恒。
- **正典名静态审计＝交付闸**：规格书行号锚定的定理名必须在对应叶源码实体在场（定义体＋Qed 全文），「延后补」注释＝不交付；缺名→定向修复（附裁决路线），两轮不成升级。
- **原文件处置**：留盘写冻结待退役（红原体=伤情归因基线）；退役=隔离区归档＋`RETIRED` 头注，非删除；退役与在飞编译互斥。
- **退役双册同步律（20261212 收官役回灌·与 cw-ci-sop §4 禁忌 23 同源）**：退役删 .v／隔离区归档必须**同提交**删 order.txt 行＋_CoqProject 裸基名行——注册行残留＝BUILD-FAIL 在编译循环收官步引爆（炉 48755887662 `order entry UpAblMetaEngine.v missing` 单行残留实证·28 分钟绿推进后死于收官步），勿误判为编译错。

## 4. 并行编译与发射

- **DEP-PRECHECK 闭包预检法（20261213 收官二波回灌）**：供给推岸前先走查目标件 Require 闭包全链——漏依赖件本体＝coqdep 第一步即毙，非编译错（炉 49014783946 DEP-PRECHECK 毙·commit 6842d85 三依赖件缺实证）。走查法：python 递归 glob＋正则抽 `Require Import` 裸名逐层展开至闭包不动点；同名候选按**源优先序**取正：Main 仓 Live > 落岸准备区 > zt 回传沙箱；实证 carriers 链 7 层深，全闭包 19 件一并落岸方过预检。
- 发射序三段：小叶真并行（`&`＋`wait`）→ 重件单叶独占温控守卫满速（帽按占空换算先读守卫日志再定，禁拍脑袋）→ 快叶收尾。重件与快叶同窗并发互相挤压占空。
- 进程处置前必勘 `Get-CimInstance` CommandLine 归属（文件路径＋loadpath）；他线在编件一律礼让；清理按具体 PID/词边界匹配，禁子串扫杀。
- 温控：`cpu_guard_v3 -TempLimit 98/99 -AllowG3 -GearForce 0`＋绝对路径 coqc（禁裸 coqc=9.1 陷阱）；`.vo` 头 8 字节必验 `436f7121 000160bc`。

## 5. 验证分层（防干磨的核心）

| 层 | 对象 | 手段 | 量级 |
| --- | --- | --- | --- |
| ① 新鲜性 | .vo | 探针：mtime ≥ 源＋魔数 8 字节 | ~1 秒 |
| ② 在场性 | 正典名/语句实体 | 静态审计 grep | 秒级 |
| ③ 内核真验 | 全链语义 | 终局 coqchk `-bytecode-compiler yes -o` ＋提取双面（Obj.magic 0/0） | **仅一次，在收官** |

- **绿者零动作**：两项证据齐的已绿叶不重编、不重验、不进复验批——中间任何「再编一遍看看」＝干磨（反模式：存量 9 叶串行重编批 15-25 分钟零增量）。
- **绿盘冻结律**：已绿盘叶对代理只读；STALE 只许确定性重编（无代理）；**同叶重铸限一次**（反模式：已绿 131 行小叶被二次重铸空转 1h37m 膨胀成 41KB 半成品）。
- **铸新先于修旧**：存量陈旧叶纯重编无代理、失败记债后置；**修复任务单≠原铸造任务单**（后者＝变相重铸许可）。
- **提取工程价值闸**：magic 0/0 只是入场券——提取 `.ml` 必含见证计算符号，<400 字节＝空壳红；能提取≠达标。
- **陈述面审计**：定理陈述窗口（800 字符）必含 Set 比较器（QleS/QltS/Z.leb/N.leb/Z.pow 系），缺＝FACE_NOT_SET；证明体降 Prop 演算合法 iff 陈述面 Set 承载＋见证 Set 面计算＋提取产物含见证计算。

## 6. 分派面纪律（工作流脚本）

- **缓存守恒三律**：ask 文本字节恒等者命中；persona 改动零代价（纪律文本进 persona 常驻，不进 ask）；**新增 ask 只许追加尾部，插队＝断链＝全量重付**（实证：一次插队＝6h 墙钟＋35.2M tokens）。
- **命中率结构≈98%**：公共数据单源只读正本＋persona 指针（每席 Read 一次）＋ask 短而稳。
- **轮帽 3＋升级阀**：帽是升级阀的触发器不是盲改的燃料；同目标两连败必升级（附最小失败目标＋goal 片段＋已试战术）。
- **铸 run 前复位工作目录**：cwd 漂移＝项目键漂移＝artifact 工作区误判（实证判例）。
- 探针/守望命令带版本令牌（`PROBE-VER=<n>`），换探针必换令牌防缓存回放。

## 7. 陷阱速查（动对应面前先对照）

| 陷阱 | 一句话处方 |
| --- | --- |
| 双 `_CoqProject` | 条目写内层正主；裸基名；根目录手抄副本不作依据 |
| SKIP 陈序 | 整链重编前删全族旧 vo（旧 vo 配新源＝inconsistent assumptions） |
| 命名空间三雷 | 禁 sed 全局改名（Ltac 遮蔽→无限自递归→内存爆炸）；裸 `N` 遮蔽 |
| 判死双检 | 编译窗无产出≠死：日志尾 Error 行＋日志 mtime 双证齐才定性；vm_compute 表区判活唯一＝rocqworker 双时点 delta-CPU（壳进程 CPU 无诊断价值） |
| 同族病批量修 | 首错定位后先 grep 全文件扫同族模式，一次修净再重编 |
| 占空帽换算 | 墙钟 ≈ CPU 时 × (1/占空比)；先读守卫日志取占空再定帽 |
| 输出超限 | 大文件修复处方禁整文件单发；输出硬纪律句前置 |
| 注册行残留 | 退役双册同提交删（order.txt 行＋_CoqProject 裸基名行）；BUILD-FAIL `order entry <X>.v missing`＝残留注册行非编译错（炉 48755887662） |

## 8. 模板与正典指针

- 拆分任务单/接力交接单/零步验真广播三模板：规程 §7.1-§7.3（按形使用）。
- 门闸配方 gate_recipe.py 原件全文：规程 §7.4（C1/C2 已实现；C3 coqchk/C4 提取/C5 魔数为规格扩展位）。
- 战术分诊正典六条：规程 §7.6（Qle_minus_iff 桥／iff 形 proj1／qmult_div_cancel／Z 级工具箱自铸／eps_elim 反证／指数 +1 松弛）。
- 案例库：案例零 KB70（20261030 谱系原点·117min→车道摊平·54.26min→28s）／案例六 C1_03 拆四叶／案例七 qwall_cp89／案例八 Z 绕道——规程 §6。

## 9. 诚实边界

全部阈值是单战役/单件回归实证（KB70·pn2/pn5·qwall_cp89·P1-B），非机制推导；「同墙族跨代复发⟹陈述形态嫌疑」是判别规则非因果证明——改层裁决仍须逐案读上游规格本意。在飞结果不预记；先读盘面与账面，再读规程与本文。


## 10. dated 路由增补（20261221·wave SETCI-RSI-EXTRACT-DESIGN-001）

- gate7 提取面 1800s 帽族八件（LW3FamScale/LW3JointFill/cwb_skirt_b27/32/33/34/40/42·CI_Set §七 D5）：**Tier-SKIP 先行**（closure-fp 基线跳过·写侧捷径·RX-18·CI_Set §八 E-1）；叶化＝fp 恒变件（基线不收敛）时的结构根治后手。判据＝跳过机器活后仍帽烧 → 叶化候令升格（帽烧响红进 triage·禁静默吞）。锚：卡 E-CI-EXTRACTION-TIERSKIP-ATOMICPROMO-20261221·cw-ci-sop §6·J。


## 11. dated 前提校验增补（20261222·证书面提取爆炸病·派发席双例实弹）

- **叶化前提=文件尺寸先测**（≥120KB/2500 行确诊线）：**提取重件级效果（30min 帽烧/干磨/每炉复发）不构成叶化前提**——小文件（10-15KB）可因证明常量误入 Separate Extraction 名单产生提取爆炸（白皮书 `extraction-cert-explosion-whitepaper-v1.0-20261221.md` §2 误诊史·八重件实测推翻叶化全案）。
- 症状→先走判决树（cw-ci-sop §4 禁忌 26·卡 E-CI-EXTRACTION-CERT-EXPLOSION-20261221）：小文件+零 stderr+确定性超时+名单含证明常量=提取爆炸病→A 规则名单过滤（非叶化）；真重提取件（名单纯程序常量仍磨）→本技能叶化轨道照旧。

## 12. dated 判例增补（20261229·aux_c 三叶拆分·墙链+fold40 收官批·EXP-20261228-0001）

- **拆刀位=实测电池定，线性外推禁**：fz 桥点成本非单调（pt39 29.2min＞pt40 16.4min·n↑ 次数↑ 但系数结构可反直觉）——候选刀位先跑本地 del-vo 电池（帽=CI 帽 2700s×0.8 安全线），全叶过线才落刀（c1={37,38} 724s/c2={39} 1750s/c3={40} 987s 全过·aux_c 单叶 4308s 必炸 CI 帽案）。
- **语句面零丢失机检形**：桥逐段 verbatim 迁移+Lemma multiset 等集断言（36/36）——机检断言代替人眼逐桥比对；桥名不动仅换消费者 Require 行=改动面最小形。
- **退役双册同步**：被拆母件退役=git rm+order.txt 删行+_CoqProject 裸基名删行三件同批（禁忌 23 在拆分场景的重申）。
- **险绿记账义务**：实测离 CI 帽 <10min 的绿叶必须记 GAP 险绿账（b 叶 {33..36} 38.4min/帽 45min 案·下波轮换重验或预拆）。
- 详 CI_Set.md §十三 D-W3·prescriptions RX-35。


## 关联索引（xlink·文档交联）

> 技能席修订段（20261229·SKILL-XLINK-RESTORE-20261229 P4 十二技能交联·SHARED-BRIEF-RESTORE-20261229 §5＋wf 脚本 HUB 授权·追加式落形·既有 125 行零字节改动）。坐标一律 roots.json 别名形（解析唯一入口=`vlt:xlink/xlink_query.py` 读 `vlt:xlink/roots.json`·人读行禁绝对路径）。

①`ciroot:whitepapers/heavy-artifact-leafification-whitepaper-v2.0.md`（canon-chain·seed）——重件识别与叶子化拆分技术规程 v2.0＝CI-12 名册条目（重件判定/叶面化三律/禁薄壳/工程价值闸·本技能蒸馏底本）。
②`knowledge:docs/重件识别与叶子化拆分技术规程-v2.0-20261205.md`（canon-chain·seed）——本技能正典单源（内容 v2.2·文件名按路径稳定惯例保持 v2.0 名·修订链见该件 §0 头）。
③`ciroot:cards/E-CI-BORNEDGE-GRADECANON-MAGICCURE-20261217.md`（depends·seed）——CI-114 卡：Born 边律/GRADE CLEAN4B/提取面 magic 载体特化术（§5 提取双面 magic 0/0 同域判例·提取秒表 1368s→8.1s）。
④`ciroot:docs/extraction-cert-explosion-whitepaper-v1.0-20261221.md`＋`ciroot:cards/E-CI-EXTRACTION-CERT-EXPLOSION-20261221.md`（depends·seed）——提取爆炸病档案与卡（§11 叶化前提=文件尺寸先测·小文件误诊史八重件实测推翻叶化全案）。
⑤`ciroot:cards/E-CI-EXTRACTION-TIERSKIP-ATOMICPROMO-20261221.md`＋`ciroot:CI_Set.md`（depends·seed）——§10 gate7 帽族 Tier-SKIP 先行路由锚（RX-18·CI_Set §八 E-1）；CI_Set §十三 D-W3/RX-35 aux_c 三叶拆分判例（§12·拆刀位实测电池/险绿 GAP 账）。
⑥查询命令形：`python -I vlt:xlink/xlink_query.py --search "<词>"`｜`--related`｜`--backlinks`｜`--hotspots`——xlink 查询 CLI（总索引 `knowledge:xlink/INDEX.md`·排查树 `--tree "<症状>"`）。
⑦经验域热点（index-only 零触）：`knowledge:cards/E-STAGING-919-B6KERNEL-OOM重件单发-锁名sed瑕疵-20261004.md`——OOM 重件单发亡体形（§4 发射序「重件单叶独占温控守卫」同域·delta-CPU 判活≠能完赛·判死双检物证分账）。

候选对齐注：本波十二技能夹并组交联（各席 hub-map 席内自铸·SHARED-BRIEF §5）；姊妹夹 cw-heavy-piece-joint 同规程同卡（联合判定入口→本夹施工面）。
canon lag 注：zcode master=本席唯一写面（镜像三步与 repo `repo:skills/` 回刷归 P5 driver/P3 ②车厢·禁自同步）——repo 侧现=旧快照，本修订 lag 候 P3 回刷＋P5 注入 xlink:auto 块＋四址矩阵对齐。
