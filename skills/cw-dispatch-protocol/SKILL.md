---
name: cw-dispatch-protocol
description: >-
  ConstructiveWorld multi-agent tasking protocol (cw-dispatch-protocol v2.10) for concurrent-wall
  countermeasures. Clauses A through V: compile throttling behind thermal guards; network single-
  flight with backoff; request merging; phase staggering; window probing; fail-loud execution; axiom
  and comment hygiene; hard-gate red retention; agent quotas with full-load rotation; single-writer
  lock protocol; slice budgets with frozen handoff; step-zero loading and reading budgets;
  assignment discipline and collision prevention; document placement declaration; submission-surface
  wording mapping; thermal linkage; three-face advance formation; runner lifecycle and cross-machine
  CI; in-flight CI conservation cancel; soft-reset integration flow; workflow-script minting law;
  concurrency quota model; rocqwash MCP audit-chain priority. Six-item redline law and card dual-
  catalog rule embedded. Load before assigning any agent, writing any task order, or broadcasting
  any assignment.
descriptionZh: >-
  ConstructiveWorld 多席位派发协议 v2.10——并发墙对策全套条款（A-Q/R'/P2/U 索引见正文条款总目）。凡派发任何席位、写任何任务书、发任何派发广播之前加载本技能，把条款 A-Q/R'/P2/U 与两组纪律（红线律 v2.0 六条＋经验卡双目录）默认内嵌进任务书与广播。触发词：派发/席位/任务书/广播/并发墙/温控包裹 cpu_guard v3/席位帽/第 0 步加载/单写者锁/切片预算/冻结交棒/fail-loud/公理卫生/注释卫生/硬闸红/三面掘进/双翼对进/并发额度/免费套餐/裁体会话/红炉节约取消/软复位整合/非快进拒。条款细则（含积压策略/ResumeWorkflowRun/四步节奏/裁体会话判例）全在正文条款总目与分条款节。
descriptionEn: >-
  ConstructiveWorld multi-agent tasking protocol (cw-dispatch-protocol v2.10) for concurrent-wall
  countermeasures. Clauses A through V: compile throttling behind thermal guards; network single-
  flight with backoff; request merging; phase staggering; window probing; fail-loud execution; axiom
  and comment hygiene; hard-gate red retention; agent quotas with full-load rotation; single-writer
  lock protocol; slice budgets with frozen handoff; step-zero loading and reading budgets;
  assignment discipline and collision prevention; document placement declaration; submission-surface
  wording mapping; thermal linkage; three-face advance formation; runner lifecycle and cross-machine
  CI; in-flight CI conservation cancel; soft-reset integration flow; workflow-script minting law;
  concurrency quota model; rocqwash MCP audit-chain priority. Six-item redline law and card dual-
  catalog rule embedded. Load before assigning any agent, writing any task order, or broadcasting
  any assignment.
---


# ConstructiveWorld 派发协议 v2.10（并发墙对策）
（**版本沿革全史指针**：题行 v2.1→v2.18 版本链长注＋条款 E/K/N 内嵌沿革碎注＋条款总目迁入注已逐字整卷迁出至 `references/version-lineage.md`——沿革全史·按需读〔考证立法时序/版本增量边界/反向修订覆盖链/判例源流时读〕；现行执法一律以本正文条款为准。）

## 锚引索引（检索导航·非新增法条——只索引既有条款现行文）
- `compile throttling`（编译节流）＝条款 A；`thermal`（温控）＝条款 A/R（cpu_guard v3 包裹·TL98·`_THERMAL_LEVEL`·thermal93_watch_v2/thermal_client）
- `curloptresolve`（＝CURLOPT_RESOLVE 的 curl 命令行形 `curl --resolve` 钉活 IP）＝条款 K NET-HEAL ①③（逐候选探活／破窗续兜底链）；`钉真 IP`（钉真活 IP）＝条款 K ①「重钉 hosts 三行活 IP」＋③「curl --resolve <域>:443:<探针活IP>」
- `DNS 劫持`＝条款 K ③破窗条；`舞步`＝条款 S#8 涉保护舞步重试环律（整舞为单位·每败必复保护 restore）；`cancel-in-progress`＝条款 S#4（main=false／PR 顶层=true）；`单飞`＝条款 B（网络单飞）＋条款 M（编译席单飞持锁）
- `红炉节约取消`（取消在飞 CI 节约令·注定红炉即 cancel·`/runs/{id}/cancel`）＝条款 S#9；`软复位整合`（`git reset --soft origin/main` 重 stage 净增量·线性提交）＝条款 S#10；`非快进拒`（non-fast-forward 拒）＝条款 S#10

派发任何席位前，把以下条款 A-Q **默认内嵌**进任务书与派发广播（用户已令默认化，无需重复请示），连同**红线律 v2.0 六条**与**经验卡双目录纪律**两组纪律（与本协议条款并列的默认项，用户令 20260924）。完整版与实证案例见 `D:\ComplexAnalysis\新算法实践\attn\包装协议v2-派发广播模板-20260915.md`。

Purpose.  The multi-agent tasking protocol (the v2.10 line): the concurrent-wall
  countermeasure clauses A through V with the two embedded discipline groups.
Interface.  Skill-package documentation face; the Skill tool loads it by name
  `cw-dispatch-protocol` before assigning any agent or writing any task order.
Dependencies.  The six-item redline law and the experience-card dual-catalog rule are
  embedded by default; the sibling skills `cw-ci-sop` and `cw-crossline-assets` pair.
Evidence.  The clause total-list and the per-clause sections carry the rules and the
  recorded precedents, so each clause is checkable against its section text.
Exit-codes.  None of its own; this file is an instruction face and defines no process
  exit code, and every command it cites keeps the codes declared by its owning tool.

## 条款 A · 编译节流与温控包裹（v2.5 增补铁律）
- **全席包裹铁律（20261006 用户令·最高优先）**：一切编译（含 Python 驱动脚本内 subprocess 调用、含任何 coqc/coqchk/rocq）**必须经 cpu_guard v3 包裹**——`powershell -File "D:\ComplexAnalysis\规范术语\温控协议\cpu_guard_v3.ps1" -Command "<编译命令>" [-CoreN N] [-TempLimit 98]`，**禁任何裸调**（热过载宕机两起直接成因=在飞席未包裹；违者=组织级违规非风格偏好）。
- 全机同时编译并发度按粒度三档分级（通用层白皮书 v1.7 §18 仲裁）：**A 档巨件族（>5K 行/>200KB/WS>500MB）≤2 硬顶**；**B 档常规大模块多席混合窗 ≤3 硬顶（1-2 舒适）**；**C 档叶面化独立小叶（1–7KB/叶，独占重建窗＋温控包裹）可 8 路满速（12 路禁）**。
- 每次发起编译前必查：`tasklist /FI "IMAGENAME eq coqc.exe" /FO CSV | grep -c coqc`，≥3 → sleep 60 重试。**〔v2.5.3 探针改形 20261007·席 1395 判例：旧探针 `grep -ci coqc` 系 `coqchk` 前四字符互染——coqchk 复核轮被误计编译道·改 FI 精确镜像名口径；死孤儿仲裁＝主会话亲验三证（delta-CPU 双采样零推进＋内存恒定 6MB 壳假死象 831 判例＋无活编译子进程）后直执 `taskkill //PID <n> //F`（Git Bash 双斜杠铁律）·席不自裁〕**
- 一轮只编一个文件；cpu_guard 绑核+LoadLimit 照旧叠加；**TempLimit 用 98 勿用 94/95**（TL98 律——本机 idle 钳位 96-97°C，95 启动线永不满足=锁死一切编译判例）。**〔TL96 修订 20261024·用户令：旧机热宕机协议不适用现机·现机 95°C 无压力·温控上限改 -TempLimit 96·新派工单照此〕**——**〔⚠ 20261112 反向修订勘误：TL96 修订条已被两道后令覆盖——①TL98 现役回归＝839ae588 终裁「三门正典形 -TempLimit 98 -CoreN 2 -AllowG3 -GearForce 0·禁回退 96/97」（Fix-I 手术令链在役实证）②条37（用户令 20261111 深夜）＝温度永不回落定谳·全席禁候窗——热读数登记不闸·发射照常（先例 coqchk 40m24s@96-97C 一气完成）·「候窗/降温放行」类逻辑全废。TL96 行存照·执法以 TL98 现役＋条37 为准——新派工单温控块一律 98〕**

## 条款 B · 网络节流（单飞+间隔+退避）
- 单飞：任一时刻本席至多 1 个在途网络请求（curl/ls-remote/API/WebSearch/WebFetch 全算）。
- 间隔 ≥30 秒：相邻两次网络调用间 sleep 30（轮询类 ≥90 秒）。
- 失败退避：超时/429/403 → sleep 120 秒再试，禁连发重试。

## 条款 C · 请求合并（一次请求多步）
- 复合 bash 命令：定位+修+编+判定合成一条命令（1 次请求替代 4 次）。
- 独立机械伤批量修：一次编译暴露的相互独立语法伤一轮全修再重编；语义伤仍逐个。
- 脚本化代替交互化：N 锚点验证=1 脚本 1 请求。
- 禁「一次一 grep」碎调用模式。

## 条款 D · 全局节流旗标
- 任一席遇 1302/429 → 立即写 `attn/_RATE_THROTTLE`（时间戳+席号）。
- 全体席位每批工具调用前查旗标：旗标在（30 分钟内）→ sleep 120 秒。
- 旗标 30 分钟自动过期；主会话负责核查与清除。

## 条款 E · 相位错峰（v2.4 20261003 用户令修订——间隔 20 秒）
- 派席间隔 **20 秒**（v2.4 20261003 用户令修订；间隔仅为相位错峰间隔，条款 B 网络 30s 间隔与条款 A 编译节流照旧叠加不受豁免）；派发时标注相位类型（编译重/修复高频/分析轻）——相位标注义务保留。
- 避免同时两席进入「修复高频」相位。

## 条款 F · 窗限试探
- 每窗开席先以 1 席试探实测当窗并发值，再按实测值满编（窗限序列 6→1→4 按窗浮动）。
- 第 N+1 席触发限流（秒级 stopped 零足迹）→ 排队候空位递补，禁硬派。
- 当窗已有用户定额时以用户定额覆盖试探值（如 6 席满载——条款 K，20260928 立法、20260929 上调），禁降额试探。

## 条款 G · fail-loud（响亮执行，20260924 增补）
- **执行： fail loud, no silent degradation——失败要响，不许静悄悄降级。**
- 降级必须显式标注＋升级方向（降级/真墙与消融等价计功，静默降级才违规）。
- 计划数≠实绩数必须响亮对照；报告/commit 数字实测替换，禁沿用计划数字。
- 编译失败=响亮报错误原文，禁静默换路线；证伪旧判词=升格，勘误单列响亮登记。
- 判例卡：E-STAGING-R120K5；全波验收口径：R120 工单 §五·B。

## 条款 H · 公理卫生（20260925 增补——R130 零公理微波＋R131 CI 硬闸判例沉淀）
- **新件/换体 Require 面禁带公理壳线**：黑名单 token `Lra/Psatz/Reals/ClassicalDedekindReals/FunctionalExtensionality/Micromega`（传播链：Lra→Rdefinitions→ClassicalDedekindReals 三公理同车；Psatz→RMicromega→Raxioms 同链）。**回潮三连判例**：W1-W3（0921）清零后 R109/R116b/commit 乙三连带回——根因=「身换壳留」（替换件旧 require 行残留）＋新件出生自带（ToyR_SupplyAssembly/PA_ToyR 判例）。
- **洁净替代判据（AA6/E951）**：Z 域 Lia／Q 域 Lqa（二者不拉公理），禁 Q 目标用 Lra（必败）；Psatz 手工链五类配方见 E951＋DSNR 七坑。
- **gate1 毒 token 守卫强制**：涉 .v 施工/换体/回写席位任务书必嵌 gate1 扫描（vendored `scripts/gates/gate1_poison_guard.py`）——命中即停刀候裁，禁硬凑；gate3 跨树 diff 随回写波必跑（防单树 import 暗雷）。
- **Born-clean 断言**：新件 born-in-place 四件套之外，波收口必过**环境级第五证**——全树 `coqchk -o`＋gate2 解析器（`scripts/gates/gate2_axioms_parser.py`）判 `* Axioms: <none>`；coqchk 日志**必带 -o**（无 -o 无 Axioms 段=NO_AXIOMS_SECTION，不可判）。
- **拆分波双闸**：拆分派席与前任在飞重叠时，**停写令＋候写确认双闸**（mtime 稳定 ≥3 分钟＋gate1 复跑）为合流安全前置——双驾并发写树=D1 式撕裂重演（R126 微波双驾判例：CANARY 半程件污染认证面）。
- **SW2 全字面**（公理战役三次实证）：`env -u` 不充分——逐 shell 全字面双 export COQLIB/ROCQLIB=9.3 现役（Rocq 9.3.0·魔数 `43 6f 71 21 00 01 60 bc`；旧 9.1 字面已废存照）＋产物存在性/魔数双证；探针禁下划线前缀。
- **休眠毒 .vo 代际检疫（20260926 增补，第四型判例）**：跨批沙箱世界播种**按 digest 不按文件名**——只准从认证净主 vo 树播种或继承上批 `Axioms: <none>` 凭证，播种前扫毒 digest 黑名单六枚（应急手册第四型节）；聚合验证一律 `coqchk -o` 且 **Axioms=<none> 判绿（EXIT=0 非绿证）**；聚合前世界全 .vo 黑名单 token 二进制普查（`_taxforensic_ws\vo_dep_scan.py`）；发现毒 vo 按 md5 白名单外科删＋净源重编消费者闭包，禁整目录硬删。
- 详细规程与应急手册：`attn\_taxinst_公理防线新件规程-20260925.md`／`attn\_taxinst_公理回归应急手册-20260925.md`；CI 硬闸已集成（run #127 起 gate1/gate2/gate3 步）。

## 条款 I · 注释卫生（20260925 增补——国际标准库目标·主支注释纪律；v1.1 清洗规则扩展）
- **注释卫生覆盖范围（三域全量）**：文件头注（A 区）＋**证明体内注释**（Proof..Qed 区间全部）＋**子结构头注**（Module/Section/Record/Instance 头部）——三域全量清洗，禁只清文件头注。
- **新件/换体交付的注释区验收**（与四关并列的注释区口径）：头注五字段齐备（模块名+数学使命/依赖清单/对标行/构造性注记/编译配方——`注释规范白皮书-v1.0` §2）＋62 禁词零＋**工程黑话词面族谱零**＋主支禁写三类零（过程流水〔席名/席次/战役名/任务书引用/横幅/「本席」叙述〕／更新日志修正记录／超标头注——过程性内容属沙箱/attn，不入主支）。
- **工程黑话词面族谱（62 禁词之外的零容忍扩展）**：战役组织族（席/本席/战役/波次/R\d+）／工程隐喻族（定谳/放电/旗舰/母本/打包/收口/收官/收割/落刀/落位/挂账/回潮/撕裂/哑弹/冰川/幽灵/金丝雀/让道/硬闸/断根/枢纽/叶件/桥件/垫片/壳线/载体/供给件/伴生件/哨兵/锚定/回写/休眠/尾插/换体/换装/沉淀/提炼/收编/融合/承接/接力/接管等）／过程叙述族（日期戳/「本轮」「前述」/更正勘误叙述）／口语非正式族（卡死/炸了/漏网/翻车/踩坑）／英文俚语族（FIXME/XXX/HACK）。
- **判定原则（兜底）**：**注释唯一受众＝无项目内部上下文的国际数学/形式化读者——凡需了解项目内部组织/战役/席位/会话历史才能理解的注释＝违规。**已清洗件按扩展词面二遍复扫。
- **交付方预清洗义务**：替换波/尾插波的交付方（含邻居协作方）须在落件前完成注释区合规——禁把流水账头注推给收编方清洗（V4-FIX 36 件整改＋批 4 H1/H2 22 件 A 区残留判例：包级整改不均衡=收编成本转嫁）。
- **清洗波工艺**（涉注释修订的席位必嵌）：普查工单先行→逐件手工 Edit 级 surgical（禁盲 sed——E946）→**只动注释区零语义**（diff 审计 hunk 全落注释区，违者回滚）→E949 级联分批（叶先行/枢纽候排程）→coqchk -o＋环境哨兵→白名单 commit。冻结面（基座 19+v2 3 含注释）先核零命中。
- 详细工艺与标准：`注释规范白皮书-v1.0`（`D:\ComplexAnalysis\规范术语\注释规范白皮书-v1.0-20260921.md`）＋cw-ci-sop §6·C＋经验卡 E-STAGING-CMT 系。

## 条款 J · 硬闸红保持（20260925 用户令立律——R135/R134 gate4 存量红判例沉淀）
- **CI 哨兵硬闸（gate1-gate4）exit1 咬合期禁降级**：禁改 continue-on-error/黄档警告/warning-only 换表面绿——动闸换绿=组织级假绿（假绿族谱第七变体）。
- **判红先辨存量红/新伤红**：判据=父 commit run 同位同因对照——同=存量红（禁动闸，转清洗波/整改波清偿）；异=本波新伤（追本波）。
- **绿唯一合法来源=存量清偿后闸自然退出 exit1**（清洗波逐批落地/rerun 认证）；前置闸夭折的连带红（如 gate4 夭折→gate2 无 coqchk 日志）不构成下游域指控，判读以域实测为准。
- **宁可红窗持续多波次，不买一次假绿。** 判例卡 E-STAGING-R135GATE-1；判例 run 36147359979（R135）/36152669096（R134）同位同因；CI SOP 侧=§3 分层判红＋§4 禁忌 12。

## 条款 K · 席位定额与满载轮补（20260928 用户令增补；20260929 用户令上调 6 席，v2.2）
- **会话席制定额三档制（v2.5 20261006 用户令）**：默认 **≤5 席**；**00:00-07:00 凌晨窗 ≤6 席**（大概率零并发墙实测口径）；当窗存在 **≥2 个「频繁编译+等待」型席位**时可 ≤7 席。编译帽 ≤3 恒硬不变（双轨制照旧）。
- **席位任务切片 ≤1 小时**：每个席位派发的任务切片不要超过 1 小时；超 1 小时的大活在派发时拆为多片多席接力，禁单片硬扛。
- **满载轮补**：完成任务的席位复核后，主会话须**及时补派新席位，始终让会话满载 6 席**——复核绿即补派，禁让槽位空转等批。
- **NET-HEAL 嵌入令（v2.15 20261208 新立·网络阻塞秒级自愈）**：任务书必内嵌 NET-HEAL 块——①三栈差分判层：MinGW curl --resolve 逐候选（OpenSSL 栈）×System32 curl（schannel）×IWR（.NET/浏览器路）——OpenSSL 活而他栈死＝hosts 层病→自愈四步（池探活→重钉 hosts 三行活 IP→双清→IWR 复验）＝秒级恢复；三栈全死＝深窗→等窗＋ghproxy 兜底＋挂窗醒守望器 `attn\_window_lift_watch.py`；先 grep hosts `^127.0.0.1`（族 7 loopback 劫持判例·删行即愈）。②席位自主修·禁等禁问主会话；升格仅限深窗 >6h／保护舞步/层属不明。③DNS 劫持窗破窗条（v2.18 20261212 增补·收官役七舞 dd2261a→88c7837 直推链判例·与 cw-ci-sop §N-NET 工具差三律同源）：深窗两面全灭时先 `curl --resolve <域>:443:<探针活IP>` 兜底链探活（MinGW OpenSSL 栈不读 Windows hosts）——有活 IP 即破窗续兜底链（内容 ghproxy raw／api 面 `--resolve` 单发）；git/api/push 分面判层照 §5 CI 操作时机律双探活。
- **全席后台运行**：所有派发席位一律 `run_in_background` 后台运行，**主会话零阻塞**——主会话保持响应面（盯守/复核/补派/答令），禁前台等待任何席位。〔v2.14 20261207 增补——监督失控坑·L10 工作流侧：`&` 混入 run_in_background 命令＝监督失控（bash 即返·python 成孤儿）——后台命令直挂 python 本体·禁 `&` 复合〕
- **与条款 F 兼容**：F 按窗试探浮动原则保留；但当窗已有用户定额（本条 6 席满载）时以用户定额覆盖试探实测值。
- **定额按会话用户令浮动（20261001 增补）**：6 席系协议默认；会话用户令可另定（判例：某会话「满载 2 席」→后续令「持续保持满载 4 席」）——当窗以最新用户令为准，主会话按令满载轮补，复核绿即补位禁空转。
- **席位帽弹性双轨制（v2.4 20261003 增补——sess_a1752f28 判例）**：总帽与编译帽双轨分立——①总帽按会话用户令弹性浮动（判例：同会话 4→5→6 三次上调皆合法，当窗以最新用户令为准）；②**编译帽恒硬 ≤3**（条款 A 全机同时编译 ≤3 硬顶＋cpu_guard 绑核兜底，任何总帽上调不抬编译帽——判例：编译红波 6 路撞墙史）；③编译/零编译席配比随任务性质弹性配型（纯文书/分析/核验波可全零编译满编提速；编译重波压低总帽保编译帽安全裕度）——取代单一固定定额口径，双轨并记禁混填。
- **双席满载制·席位循环制（v2.7 20261024 用户令 27 立制）**：战役现役席位维持**满载 2 席**（一席编译线/一席前置预备线·按战役相位动态配职）——**席位循环三步：席毕→主会话验收（战果/账册/回执核验）→补缺维持双席**；验收通过前空缺不补·验收通过即补位令同发。补位优先序＝关键路径前置件（R4 预解剖/五证预配/落装包/预热）＞平行线（M 线/邻居接编）＞收官事务（终报/技能回灌/记忆归档）。运转实录：S15 预热席（agent_f295a52b）收官→空缺由 S15 R4 预解剖席（agent_491b239f）补位→预解剖席毕空缺由收官事务席补位；S14 接任席（agent_ff0b03b2）一杆到底为另一常载。与条款 K 关系：**满载 2 是下限运营制·帽三档制是并发上限安全制（默认≤5｜凌晨窗≤6｜特殊≤7·编译帽≤3 恒硬）——两者并行不悖**；席位退役不注销（复活通道保留·SendMessage 原席即恢复上下文）与挂单-恢复模式（CronCreate 单发闹钟·recurring=false 显式）照用。

## 条款 L · 单写者锁协议（20261001 增补——LW M0 终装面判例沉淀；v2.4 20261003 五弧/三证/R 版恢复制成文）
- **主件写权=锁制**：对共享主件（终装面/主文件）落刀前必立锁——**独占创建**（noclobber 禁覆盖写）`attn/_CPULOCK`，内容=`seat=<席号>-exec|claim=<作业>|prev=<前任>|ts=<ISO 时刻>`；**立锁后立即读回验 seat==self**。
- **锁纪律五弧（v2.4 20261003 成文——全程弧序不可缺段）**：①**noclobber 独占创建**（`set -C` 禁覆盖写，已存在即让位退出留痕）→②**读回自署名**（读回验 seat==self）→③**窗内周期抽读**（持锁期定期回读锁面验 self 仍在——LOCK-PERIODICREREAD，锁窗内静默消失判例）→④**失锁自让**（抽读发现锁面易主或消失——立即停止一切写权面作业并响亮留痕申报，禁借旧锁凭据续写）→⑤**收口改名留痕**（作业完成后锁面**改名**为 `CLOSED-<席号>-<日期>` 形留痕，禁静默删除——删除=审计链断，判例卡 LOCK-PERIODICREREAD 族）。
- **零接管零触碰他席活锁＋判死三证**：锁面在＋其沙箱写痕新鲜（分钟级）=他席活体在飞——禁碰锁禁触其领地。**孤儿判死三证（v2.4 成文·610 判例）**：无回执在盘＋沙箱写痕停滞（超席次周期）＋持锁进程不在——**三证齐备方可判死，缺一即按活体对待**；**僵尸锁三证（745 判例）**：锁面在＋写痕停滞＋进程不在，而作业实已收口（遗物有回执/锁面系遗忘）——僵尸锁由主会话**改名留痕**处理（优于删除，留痕名含 CLOSED-<席号> 供审计），孤儿锁与僵尸锁均由主会话仲裁，席不得自裁。
- **R 版恢复制（v2.4 20261003 增补·20261002 判例）**：宿主批量回收/席位批量坠毁后，恢复作业以 **R 版（重派版）为恢复单位**——主会话按原任务书＋挂起账/冻结交棒四件套重铸 R 版任务书（R1/R2…序号递进）；**死席遗锚**（其在盘锁面/指针/旗标/半成品锚）一律**改名留痕**后由 R 席重建同名锚，禁 R 席沿用死席锚原件（防双主嫌疑与 TOCTOU）；恢复序=磁盘验尸三分表→遗锚留痕→R 版立锁（条款 L 五弧照走）→遗产续作零重做。
- **挂起-恢复弧**：用户令挂起=在飞席全数 TaskStop 定格＋孤儿锁仲裁清理＋**挂起账落盘（恢复席唯一取件入口：定格锚/在飞档位/恢复序）**；恢复席以挂起账为唯一起点，禁凭记忆续作。
- **领地申报**：任务书必含领地面（自建沙箱路径）＋禁碰清单（他席沙箱/注册面三锚面/红件/备份目录）；跨席零交叉为默认，共享面一律走锁。
- 判例卡族：LOCK-RACE-MV（TOCTOU 后 mv 覆写前席锁面=双主嫌疑）／LOCK-PERIODICREREAD／LOCK-BATCHREESTABLISH-OVERTAKE（批间重立覆夺）。

## 条款 M · 切片预算与冻结交棒（20261001 增补——LW M0 终装面判例沉淀）
- **发数预算**：编译席任务书必带**全程发数预算**（沙箱＋主件＋复验合计；判例口径 5/5、7/7、≤8 发）——**恰尽即冻结**，禁超发硬扛；超顶与超发同罪，响亮声明后停刀。
- **冻结交棒四件套（v2.4 20261003 成文体例——741→800 接力链九棒验证）**：①**正本 md5**（staged 块逐件）＋②**进度账**（精确到行号/发数）＋③**入口指针**（下一发预置修复/续席取件入口，turnkey 可续）＋④**遗物清单**（沙箱件/锚/旗标逐件列名并注明处置态）；附**回执**（总判定段/检索台账/计划vs实绩）为随行第五件；续席「遗产续作」以冻结件为唯一起点，零重做。
- **量级定谳拆片**：单砖实耗达派令预算 1.5-2 倍或长窗零产出（判例：63 分钟零产出）→判**任务越单切片量级**，拆片重派（两片施工单入沙箱冻结），禁原地续吞。
- **单写者纪律**：同一块/同一主件任一时刻恰一席持笔（编译席单飞持锁＋非编译席并行只读的相分离）；「绿后落装」时序=沙箱全绿→立锁→落装→四关→删锁；顺序契约步（如 δ 类激活禁先于 γ 类落装）写入任务书照单执行。
- **反陈旧锚**：一切引用以开工时盘面实测为准（md5/行数三读稳态）；派令账与盘面不符时以盘面为准并响亮登记（BASELINEDRIFT），禁按令账字面寻件。

## 条款 N · 第 0 步加载与读单预算（v2.4 20261003 新立——用户令；sess_a1752f28 38 席全量执行验证）
- **每席开工第 0 步＝经 Skill 工具加载对应技能全文＋grep 检索台账**：席位开工必先经 Skill 工具加载其任务对应技能（涉 .v 施工/编译=cw-ci-sop；涉派发/任务书=本协议；涉论文=cw-paper-sop；**涉深度探索/深度挖掘/前沿攻坚=cw-deep-mining〔v2.5.2 增补·20261007 用户令〕**），并 grep `ConstructiveWorld\演变\经验\检索索引.md` 任务关键词定位判例卡——**经验卡是修订/施工素材的正式载体**，判例引用以卡号为准；禁凭记忆或会话转述替代技能全文（转述丢条款=约束力流失源）。凡立「墙候选/真墙/开放前沿」判定＝必附复审触发条件（cw-deep-mining §1.2·无复审条件的墙判定不予收口）。
- **子代理技能面缺载兜底（v2.5.1 20261007 新立·席 1355 判例；v2.5.4 20261007 深夜增补绝对路径双轨·「Skill is not allowed for subagent」问题定谳）**：Agent 工具派发的席位会话，其 Skill 可列面系**平台筛选子集**（实证判例：同席 cw-dispatch-protocol 可载而 cw-ci-sop 报「Skill is not allowed for subagent」——两技能 frontmatter 同构同目录·无用户侧配置面可强制放行·属 harness 内部机制）——**双轨解（不依赖席侧 Skill 装载）**：①**派发方义务**：凡派编译席/涉 .v 施工席，任务书必须**内嵌 cw-ci-sop 关键律块**（①绿判四件套 EXIT/日志 Closed+无 Error/魔数 `43 6f 71 21 00 01 60 bc`〔Rocq 9.3.0 现役〕/vo 新于 v ②REPL 假绿律〔绿判唯一=编译五证·REPL 仅取证〕③SW2 全字面双 export＋魔数双证 ④gate4 `--file` 规程〔沙箱 `_` 前缀件必须 --file〕⑤温控包裹·条款 R）；②**席位侧盘面直读（等效装载·多席验证）**：任务书统一附技能绝对路径——`C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md`（其余技能同目录换名）——席用 Read 工具直读全文执行（技能本质即文本·效果与 Skill 装载等同·禁席自行寻路浪费时间）；席位侧可加载照常加载并回执登记，不可加载按①内嵌块＋②直读执行并响亮登记缺载（禁静默）。
- **读单预算制（精简第 0 步体例）**：任务书前置读单（必读卡/必读文书清单）须配时间预算——读单总耗时派定量（≤N 分钟），超量的拆**预备席并行消化后交提要**给执行席，禁把十余份全文串行塞进执行席第 0 步（用户质询判例：前置读单过多=串行开销，挤占执行窗——条款 K 切片 ≤1 小时的隐性蚀耗项）。

## 条款 O · 派令纪律与对撞防再犯（v2.4 20261003 新立——ARB724/724R/739/763R/765 判例族成文）
- **first-lock-wins**：同主件双席对撞时，**先合法立锁并读回 self 者全权续作**，后至席即让位退出留痕（ARB724 判例）——禁后至席以「任务书在先」主张覆夺（覆夺=LOCK-BATCHREESTABLISH-OVERTAKE 同构病）。
- **同派令禁重复派 R 变体**：同一派令已产出在飞席时，禁对同令再派其 R 变体（724R/739 两案：变体席与原席同窗互撞=双主撕裂源）；重派前必查该令产出席位状态（在飞/已收口/已坠）。
- **派令唯一性自查**：派发前主会话对同领地面/同主件做在飞席唯一性自查——候选新席领地申报面与一切在飞席领地交集=∅ 方放行（条款 L 领地申报为输入）。
- **双侧并行清洗对表律（v2.14 20261207 增补——L11 多侧并行清洗协调判例）**：多席并行清洗同域（同批/同族）放行前，主会话先对表各方在飞清单——重叠损耗工时不损耗树洁净（两侧同洗实证：已合规件仍被重复最小修改·SHARED「当前行数」字段对已净件不可信；树面四道并拢兜住＝union 收据＋注册面拓扑重排＋S1 三方相等＋preflight 四屏拦截，170 净数零重复〔注册面重行 0/批内 md5 互查 0/跨批互查 0·一手三检〕）；「当前行数」类台账字段勘验一律以注册面/树面实测替换。
- **mid-flight 改令即达**：作业中途改令（改目标/改预算/改落位）必须以 SendMessage 直达在飞席，并经其**显式让位或承接响应**方生效（763R/765 两例：改向即时送达=零废工）；改令未达=原令继续有效，禁主会话按新令对原领地另派（与上一条联动防双主）。
- **锚值六位法条**：派令锚值（ID6/轮次号/坐标锚短码）一律**六字符**（NUMTRIAD/ANCHORFMT 判例：sess_a1752f28 我方派令两次 7 字符违例）；派发前机械校验长度，超位即改。
- **扫验 provenance 律（v2.6 20261023 增补——S11「隔壁活洗」误判反转判例·work_S11_fire 箱）**：扫验/勘定席判「他机在写某箱/某件」前必查**写者系谱三证**——①**写者居谱**（本机在飞席清单×其领地申报面：该箱是否某在飞席的合法工作面/共享同步路径）；②**文件系谱**（疑似「他机产物」的 md5 是否与本方某席工作面正本逐字同——经共享文件夹同步入场＝己方产物假象）；③**时点吻合性可否由己方席位活动解释**（同时段并发＋箱在共享同步路径＝最常见假象源）。**禁仅凭「文件增长＋时点吻合」定论他机在写**（判例：w1 正本 md5 实系我方头部面自己的正本·FIRE1-33 系它自己的 33 炮——扫验席误读为他机活洗→头部面冻结令错发后撤销）；确证误判后冻结令即时撤销＋律文回灌。共享同步路径上的箱，扫验结论必须带 provenance 链三证，否则降级「来源未定谳」禁作为派发决策输入。

## 条款 P · 文书落位路径差申报（v2.4 20261003 新立——753/758/763 三案文书落工作区根非 attn/ 约定位·主会话勘验扑空误判）
- 产出文书（执行记录/总单/审计书/交棒账）的**落位路径必须在派令中显式指定、在产出文书中显式申报**（绝对路径）——路径差≠未作业（三案主会话按令勘验约定位扑空，误判「文书未产」实系落工作区根）。
- 约定位落位失败需改落位时（权限/路径长度/编码），在产出文书首行申报**实际路径＋原因**，禁静默改道；主会话勘验按「派令路径＋申报路径」双位查。
- **绝对路径律（v2.6 20261023 增补——S11 席位路径差判例·条款 P 的任务书面强化）**：席位任务书内的一切**输入件/输出件/交割账轮读/技能装载路径一律绝对路径，禁相对路径**——相对路径按席位会话 cwd 解析，cwd≠包根时全输入件「缺席」（判例：S11 新尾翼席按任务书相对路径解析到会话 cwd→全输入件缺席→其按 fail-loud 响亮停笔〔处置正确〕＋误把主仓旧快照当环境佐证；修正=同席绝对路径重派）。交割账**轮读**用相对路径同样致病——在自身 cwd 轮读未见图他席账（S12 首波判例·续席令已纠正）。**技能多版本并存坑同源**：同名额技能多版本并存时（本机 `.agents` 版 vs 任务包包内版·版本可差整节），任务书必须以**绝对路径＋版本号**点名读哪份（判例：本机 .agents cw-ci-sop v1.9.1 无 §1·F·包内 v2.0 才是现行——席必读包内版绝对路径）。

## 条款 Q · 提交面用语映射义务（v2.4 20261003 新立——用户令「审稿人视角＋主流库规范」最高裁决尺；术语表 §4.5 两级规则〔不存在豁免〕同步）
- **两级规则**：本协议条款与任务书/派发广播属**内部工程文书（不受限侧）**，内部术语（席/落刀/台账/回执/工单/候令等）合法使用；但其**产出物流入提交面**（随稿补充材料/库件注释/注册面文本/论文正文——评审可见面）时，必须按 `D:\ComplexAnalysis\规范术语\术语表-通用-项目级` §4.5＋《注释规范白皮书》v1.5 §4 **映射改写**：落刀→修改、回执→执行记录、席/席位→修改者/核验方、收官→收尾、现势→当前版本、台账→记录清单、工单→任务指令、候令→待执行等（全表以术语表 §4.5 为唯一权威，白皮书 v1.5 为注释轨同源禁令）——实绩在卷：794/802 席已在库件注释执行「落刀→修改」。
- **判例引用双语纪律**：条款与任务书引用判例一律「**规范形表述＋判例卡号**」双层——卡号供内部溯源，规范形供任何外流语境直用；**禁把战役语原样铸入流向提交面的条款/文本**。
- **审稿人裁决尺**：一切新立约束以「**mathlib/CPP 评审读到这句话是否观感不适或暴露内部工作流**」为判据（判据原文见 `D:\ComplexAnalysis\规范术语\违规表述登记-正式版与补充材料-20261003.md`；术语表 §1.5 三分判据〔领域标准词/已定义隐喻/项目行话〕辅助定位）。

## 条款 R · 温控联动铁律（v2.5 20261006 新立——用户令「全席全脚本包裹·防热过载宕机·凡智能体启动即遵循」）
- **三件套 canonical**（`D:\ComplexAnalysis\规范术语\温控协议\`）：①哨兵 v2 `thermal93_watch_v2.ps1`（10s 轮询·G0-G3 滞回边界 92.5/88.5/85.0＋斜率前馈＋心跳写·写 `_THERMAL_LEVEL`）；②`cpu_guard_v3.ps1`（档位占空 G1 放7挂3/G2 放3挂7/G3 喘息＋G≥2 子树降优·双线制 StartTempLimit 默认 99/TempLimit 93）；③`thermal_client.ps1`（`-Query` 读档/`-Polite` 档位×优先级自愿让渡——编译席=high·分析席=normal·盯守=background）。
- **全席联动**：一切编译走 cpu_guard v3（条款 A 铁律）；**长循环席每轮循环调一次 `thermal_client.ps1 -Polite`**（bash 轻量式：`g=$(head -1 "$LF" 2>/dev/null | grep -oE '[0-3]' | head -1); g=${g:-0}; case $g in 1) sleep 1;; 2) sleep 3;; 3) sleep 8;; esac`）。
- **TL98 律**：`-TempLimit` 用 98 勿用 94/95（idle 钳位 96-97°C·95 启动线永不满足=锁死一切编译判例）；`-StartTempLimit` 默认 99（温度位实质旁路·防热主防线=运行中挂起线 93C＋占空限流）。
- **G3 tmokill 律**：G3 档禁 taskkill 杀编译进程（HANG 定谳唯一合法路径=G≤1 复测＋慢件律 delta-CPU 判活；G3 热期定谳无效·tmokill 占空膨胀 ~4-5× 反致杀链污染环境红）。
- **fresh 断言（观察者律）**：消费 `_THERMAL_LEVEL` 必核时戳——**>2min 无更新=哨兵写手死，禁盲等**（响亮申报后改单车道 guard 保护下开炮·候 G≤N 空载下是结构性死锁）。
- **温升反馈闸**：炮间温升 >2°C 即停（再炮候回落）。
- **死锁判别与解除**：档位冻结＋全席让渡＋coqc=0=死锁——照白皮书《温控协议v3运转律与死锁裁定白皮书-v1.0-20261006》（`ConstructiveWorld\演变\经验\docs\`）＋卡 E-STAGING-1272-THERMALDEADLOCK-RULING（单车道哨兵化开炮五条）。
- **v4 三机械闸（20261010 用户令整批立法——三起 0x124 WHEA 硬件宕机取证后，把纯纪律固化为机器闸门；详文同 cw-ci-sop §R2 节末）**：①**鲜度闸**——`_THERMAL_LEVEL` mtime 陈旧 >120s/缺失/不可解析 → guard/client 退保守 **G3**（禁盲 G0 全速）；②**G3 发射闸**——档位 ≥3 或 `_THERMAL_CRISIS` 在挂 → guard 前闸机械拒绝发射（exit 3），唯 `-AllowG3` 显式授权可越（越权留痕·GearForce 非凭证）——**派令面含义：G3 期真要开炮的任务书必须显式写明 `-AllowG3` 且注明授权来源，否则 guard 拒发即正判**；③**WHEA 危机闸**——哨兵每分钟采 WHEA-Logger 速率（窗 10min）≥20 强制 G3＋写危机旗，<5×3 采自愈清旗（双验证：82/10min 落旗·2/10min 不落）。配套：哨兵 Mutex 单实例闸（命令行匹配制误杀发射壳判例）／`TJMAX-CLAMPED` 注记／`_THERMAL_HARDFAULT` 留痕（G3 持续 ≥120min 建议关机）／93 旗标逐轮重写／**rogue ACPI 哨兵已隔离**（`thermal93_acpi_watch.ps1.QUARANTINED-20261010`·任务 CW_THERMAL93 重启后空转·管理员可 /delete 收尾）／HKCU Run `CW_THERMAL_WATCH_V2` 自启 v4／`cpu_guard.ps1`=shim（**编辑一律落 cpu_guard_v3.ps1**）。
- **v4.1 派发即广播律（20261011 用户令「固定模式·不用每次都说」·同日二次令「工单直接嵌入·含技能装载·免广播」）**：温控 v4 包裹、注释规范、红线律、技能装载令**一律不再逐席广播**——**每份工单提示词直接嵌入 v4 标准块全集**（①温控两形块＋②共同尾行技能装载令＋③编译席形④注释规范＋⑤红线律——派发方写任务书时按席型原样附入＝履约·缺块＝派发方违规 fail-loud 补发），对在飞席的广播仅用于追加令/排程变更。席回执须登记「已载」（第 0 步装载项）。**v4 标准块模板（两形＋共同尾行）**：
  - **编译席形**：①一切编译（coqc/coqchk/提取）必经 `powershell -NoProfile -ExecutionPolicy Bypass -File "D:\ComplexAnalysis\规范术语\温控协议\cpu_guard_v3.ps1" -Command "<命令>" -TempLimit 98 -CoreN <N> -AllowG3`（授权源＝<用户令原文·回执逐炮登记>）；②fresh 断言＝**读磁盘文件** `D:\ComplexAnalysis\新算法实践\attn\_THERMAL_LEVEL`（cat/Get-Content·非环境变量——判例 1721/1722/1723）·Δ<2min·不过停工申报＋炮间冷却 ≥120s＋温升 >2°C 停炮＋禁 taskkill＋禁自启哨兵（Mutex 正本已持有·重复启 exit 6 属正判）；③guard exit 3（G3-HOLD）＝机械闸正判，候冷却重试或冻结交棒，禁绕闸裸调；④**注释规范生成即合规（20261011 用户令·新件生成时即合规·禁事后清洗**——事后清洗属独立战役）：Read `D:\ComplexAnalysis\规范术语\注释规范白皮书-v1.0-20260921.md`（v1.8）并回执登记「已载」；**三区制**（A 区头注五字段〔模块名＋数学使命一句话／依赖清单／对标行／构造性注记／编译配方〕·禁席次/战役流水/日期戳/坑卡引用/预算耗时入头注·头注 30 行帽｜B 区横幅＝数学主题名禁空洞名｜C 区关键定理声明用 `(** … *)`·证明注释写数学理由·标识符一律真名禁绰号·情形写「情形 n=0/归纳步」）；**全禁词总表零容忍**（工程比喻/过程流水/口语拟人/admit-axiom 词面〔G1 注释轨 0 容忍〕/「trivial·显然」夸饰——按 §4 映射表改写·尺＝mathlib 评审可否接受）；**句点-注释词法陷阱**（`.(*` 项层投影·句点后须空白）；**既有件注释改动**＝行数 1:1＋CR 守恒＋剥离逐字节相等验证；born 前自检 `gate4_comment_guard.py --file <件>` FAIL=0/hard=0（`_` 前缀件 --file 显式传入为正道）＋UNREADABLE=0＋gate1 注释轨 0 命中；⑤**红线律 v2.0 六律生成即合规（20261011 用户令·防 Prop 泄露）**——Read `D:\ComplexAnalysis\规范术语\纯构造性纲领与红线律白皮书-v2.0-20261008.md` 并回执登记「已载」：**律二 Set 承载**（一切有名语句＋字段位全 Set/Type·连接词谓词位用 QltT/QleT'/Id/leiblw_Id/sigT/bool 等 Set 形·**Prop 语句禁新铸**（例外册封闭类外）·体内构造性 Prop 推导合法·判定谱＝注册目标谱·**Prop⊆Set 累积性——sort 归属类探针设计级禁用**）｜**律一 构造性**（语义四禁零容忍·gate2 `Print Assumptions` Closed 兜底·**新件主定理禁 solver（lia/nia）收尾**——辅助件 solver 回执申报·**例外登记册无登记之例外＝违规**）｜**律三 实质律**（使命语句实质推导链·禁单发 exact/reflexivity 空壳收尾·定义 `Defined` 透明）｜**律四a**（born **六证制**：原五证＋**提取差分零失名**——语句名全集 N vs OCaml 符号集 M·差集即泄露＋Obj.magic=0）｜**律五 诚实接口**（非可判定前提 Set 形显式披露）｜**律六 签名稳定**（改导出签名必出迁移账）｜**自检六动作**照白皮书 §六（禁词=0／SortAlive 零泄露／实质律／Obj.magic=0＋差分／RunAlive〔末棒档〕／gate2 Closed）；语句面草案席（零编译）草案一律 Set 承载形＋诚实接口披露位标注。
  - **零编译席形**：①fresh 断言同上；档位文件陈旧 >120s/缺失按保守 G3 解读（鲜度闸·非故障）；②`_THERMAL_CRISIS`／`_THERMAL_HARDFAULT` 旗标发现即如实入回执；③禁 taskkill、禁自启哨兵。
  - **共同尾行（技能装载令）**：Read 直读对应技能全文并回执登记「已载」——编译/CI 席＝`C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md`＋`cw-dispatch-protocol`；摸底/深挖席＝`cw-deep-mining`；论文席＝`cw-paper-sop`；子代理 Skill 面缺载时直读等效（v2.5.1 双轨解）·任务书统一带绝对路径禁席寻路。
  - **⑥第 0 步检索令（v4.2·20261012 用户令「零步骤就要先检索经验卡条目和对应的技术文档或白皮书……应该在派工单时就自动加入，而非非要用广播的形式」）**：每份任务书第 0 步默认内嵌三件套（与①-⑤同批附入·缺件＝派发方违规 fail-loud 补发）——**⑴经验卡检索**：开工任何动刀前先 grep `D:\ComplexAnalysis\ConstructiveWorld\演变\经验\检索索引.md` 任务症状串（**≥3 条**·含检索台账节〔症状串|关键词|命中卡|是否采用〕于回执——承经验卡双目录纪律「先检索后动手」）；**⑵技术文档/白皮书正本装载**：按席型 Read 对应规范正本并回执登记「已载」——论文席＝术语表 §4.5/§4.6＋补充材料规范白皮书＋注释规范白皮书；编译/CI 席＝任务书必读卡群清单逐件直读（卡号由派发方按任务域预选写入）；深挖席＝cw-deep-mining 引用的复审条件卡群；**⑶技能装载令**（即上方共同尾行）——三件一并写入第 0 步·对在飞席仅在追认/补漏场景发追加令（非基线广播）。
- **双编译权主次制（20261011 用户令·条款 K 增补）**：总帽 6 席时可设**两席编译权**——主席持编译道·次席待备（只读预勘/证明规划/沙箱核验等零编译作业照常），**任一时刻实际编译 ≤1**（热单车道不破）；主席冻结/完工即交棒次席（调度方 SendMessage「lane free」或车道锁文件交接）·次席零派发延迟接道。次席任务书须显式写「编译权＝次·主席在道期间禁一切 coqc/coqchk·待备作业清单照列」。
- **双车道双槽位调度制（v2.6 20261023 增补——S 系战役用户令·替代单登记表全局梯队）**：cpu_guard 加装 **`-Reg` 参数**（分道登记表·缺省不传=旧行为逐字节同）——**M 车道**＝`-Reg reg_m -Front 1 -Mid 0`（长线巨件专槽·如 24,636 行级巨件长期占用·炮毕链回驱动清剩余小件）；**S 车道**＝`-Front 0 -Mid 1`（短平快炮线·每炮固定 MID nice10·一次一炮）。两道独立队列**互不排队＝合计双编译并发·各线各握一编译权**·有序共享 CPU（车辆汇流隐喻·防巨件独占全机/防炮线被巨件饿死）；多第三线（探针/增援）按 `-Reg reg_<x>` 另开分道登记·nice10 串行单道·全系统峰值编译道数仍受编译帽 ≤3 恒硬约束（guard 自节流兜底）。**教训同步**：①巨件禁 BACK 档（判例：巨件 10.2h 打入 BACK nice19 爬行后被 SIGTERM 白烧——Mac 端 BACK 档 taskpolicy 挂死病见 cw-ci-sop §R2 v2.1 Mac 通路增补·巨件要么 FRONT 专槽要么候机时窗）；②驱动脚本 fail-loud 分支必须实装（判例：`pending` 未定义 NameError 首红即炸——异常路径也要写完整禁留半截）；③-guard -Reg 目录未建先写槽=时序病（驱动启动先建目录再引用·cw-ci-sop §R2 Mac 通路增补同条）。
- **CI 期控制台纪律**：runner 控制台只看不动（点击/选择/击键=击杀判例 exit 0xC000013A·根治=服务化工单 T5 候管理员）。

## 条款 R' · 三面掘进阵型（v2.6 20261023 新立——S11/S12 用户令三面同掘实证·大模块消解/洗波战役标准阵型；S10 单席→S11 三面→S12 五席阵演进定谳）

单一大模块洗波/消解（≥3,000 行或 ≥100 站量级）默认**三面阵型**，单席直掘仅限小件：

- **头部面＝唯一编译线**：正本写权独占（条款 L 单写者锁叠加）·nice10 单编译槽·**墙谱推进制**（编译红点即墙·逐炮推进·停滞 3 炮熔断候裁）；三账（甲乙丙/中尾援）收割权在其·veto 权在其（红笔记否决）。
- **中间席＋尾翼席＝零编译弹药面**：各守带域（中=[前沿+300, 中界]·尾=[中界, EOF] 倒挖）·产**机器可应用交割账**（JSON·old 串逐字＋count_assert 断言·UNCERTAIN/REVIEW 站禁硬配如实登记）·零正本写；正本系移动靶——账条以 old 串断言自甄别漂移（行号漂移常态·收割以断言为准）。
- **增援席（可选）＝三职**：①探针先证（UNCERTAIN/REVIEW/前沿复杂站隔离探针一发 ~2min→升格 CONFIRMED 入援账——换首发率）②前改预铺（前沿+300~600 行内 CONFIRMED 条目施于前改副本·零正本写）③紧急接力（头部熔断/超时接任正本线·回执声明后）；探针 nice10 串行单道。
- **预算届满交棒制**：编译席预算（时间/发数）届满即冻结交棒——条款 M 四件套＋**交接账**（刀形族谱＋坑谱·判例 `_S12首波交接账` 体例）＋续席「首发=前沿处方直用」turnkey 接火（续席炮号接续·禁重数）。

**边界律（S10 双席咬合事故血训）**：前置/后援席与编译席的**活动区必须硬隔离（≥前沿+50 行禁入）**，禁自扩授权进编译席编辑带；带内只诊不配——咬合根因实证=移动前置席自加扫「前沿+50 盲区带」与主炮活动编辑区重叠（@8126 反桥事故同源）；多席界面冻结制：咬合征兆（账 stale/炮账欠账）即令铸交接文档停炮待命。

**两法并存分流**（S10 六十炮实测：账收首发 93%〔42 站〕/自配 82%〔44 站〕·账收零否决）：到站有 count==1 账条→**账内收割优先**；无账（账外站）→**自配**（纪律三件：签名第一手〔世界件 grep 实签·禁凭记忆/禁行文猜方向〕＋复杂站探针先证＋修正回填炮账禁回改账本）；新墙型（环境引用错/三源同误）→自配独占＋**三源对照勘验**（尾段源/底本/世界件三方 grep 先定「生而带债 vs 缝合掉件」）。分流判据一行：「红点行有账→收割；无→自配」。

**R4 预扫兼职＋消费位专扫兼职**：三面中任一零编译席兼跑全文件 R4 预扫（cw-ci-sop 条款 R4 预扫前置律·S10「EOF 后 72 magic 意外」的前置化正解）与消费位六式专扫（cw-tail-supply §12.1·「语句面 earn≠消费位清」——预算禁以编目子集外推）。**弹药总量记账**：S11 实证中 174＋尾 137＝311 条全带预配→头部面纯收割冲刺（40-52s/炮→1 炮/分钟加速曲线）；S12 反例实证（编目 60 站被证伪·真债 530）→预算上修·阵型维持弹药扩容。

**写权矩阵显式律（v2.7 20261024 增补——三代对撞事故链判例）**：凡两席以上共处一战役，**写权矩阵必须随阵型令显式下发**——谁独占正本写、谁限副本域、谁零写（只读＋交割账），逐席逐域点名，禁默认禁推断。判例链三代同根：①S10 双席咬合（尾翼丙自扩「前沿+50 盲区带」扫进主炮活动编辑区·跨文件对撞·@8126 反桥事故同源）→②S12 双席对撞（前改席直铺入头部面工作面·同文件异副本·幸 count 断言＋编译仲裁双保险同基收敛）→③S14 正本覆写（FA 席正本炮 161-163 间被外部覆写·12 位刀被回滚·真凶未获·嫌疑收窄未定罪）。**嫌疑席自证清白三件套＝命令级（cwd/命令行实录）＋句柄级（lsof 全量 open 记录·成例：正本唯一 open 句柄系 Spotlight mdworker 只读 r 态）＋操作级（全程 cp 读出＋md5/sed/grep 只读·基线快照留证）——禁口头无责**。配套防线：编译席炮期挂 lsof 监视正本（tree_lb 专席成例）＋增值炮/前改炮落域钉死（副本域禁触正本域·S14 verify2 限 work_S14_verify2 域裁定成例）＋席位路径差律（条款 P）与绝对路径律协同。

**预勘-炮证闭环·攻守同盟（v2.7 20261024 增补——S14 接任席全域预钉判例）**：接任席开工**零发预勘制**——接棒复核毕、首炮前，对「接棒点→EOF」全域跑一遍机械预勘（配方族正典形逐站预钉·预钉清单随炮账入档），再按清单开炮——**预钉站即炮·炮证逐站回填预钉＝闭环**（判例：S14 接任席零发预勘 L14060-14774 全域三站预钉〔cauchy_le 双 apply 删一/L14390 HhalfQ→HhalfT/π 域传递闭包细节〕→十发九克段预勘三站全命中·L14334-35 精确兑现）。**预勘漏网也要入账反哺模式库**（pair_close_step 误开门＝预勘漏网新现形·同族秒克·如实记）。攻守同盟含义：守席（预勘/弹药/复核/预解剖）产出直接铸成攻席（编译线）turnkey 弹药，攻席炮证回填守席账本——veto/互助机制贯穿（S10「前沿+50 盲区带」事故的正面形态·边界硬隔离律仍适用：预勘带只诊不配）。守席作业细化＝cw-tail-supply §12.6（v1.2）。

**CI 操作时机律联动指针（v2.7·候选①联动）**：跨机 CI 操作（rerun/cancel/push/runner 拉起）归「先诊后炮」域——操作前双探活（本机→github 通道＋对方 runner 域）·网络死窗期禁一切 rerun/push·判据全文＝cw-ci-sop §5 CI 操作时机律（#291 attempt2 网络夭折判例）。

## 条款 S · runner 生命周期与跨机 CI 协作律（v2.8 20261026 新立——set-runner DPAPI 断线 9 天根因定谳＋tau CI 沉没/Rerun 全链判例）

1. **WMI＝跨会话存活正形**：`Start-Process -WindowStyle Hidden` 直子**在本平台会被会话清理带走**（20261026 实证：Main listener 06:31 Start-Process 拉起→15:41 job 完成后双进程无告别消失；同刻 WMI 拉起的 π listener 存活 12h+）——**runner 拉起一律 `Invoke-CimMethod Win32_Process Create`**（父=WmiPrvSE 脱离会话树）；launcher 文件一律 Write 工具直写（printf/python -c 经 bash 双引号连吃 `\b\a` 转义两连判例·损坏 wrapper 勿射）。
2. **DPAPI「migrated settings」残标判例（set-runner 断线 9 天根因）**：runner 自动更新执行 settings 迁移后落 **`.runner_migrated` 残标＋凭据重加密不可解**→每轮 CreateSessionAsync CryptographicException（「该项不适用于在指定状态下使用」GBK 乱码形态须防）→run.cmd 循环空转→offline N 天而 diag 尾只剩旧日志。**判据树扩充（R6 之后）**：offline＋diag 无新日志＋进程循环空转→`ls -la` 找 `.runner_migrated`→备份 `.runner/.credentials/.credentials_rsaparams/.runner_migrated` 四件→删→API 取 registration-token（POST /repos/<r>/actions/runners/registration-token）→`config.cmd --unattended --replace --url <u> --token <t> --name LIVE --work _work` 全新注册（R1 级正当：注册已失效）→WMI 拉起→Listening＋runners API online 双证。
3. **三监听指纹甄别律**：本机多 runner 并立（Main/π/Set 三目录三身份）——判活与杀放一律以 **CommandLine 路径归属**为指纹（`Get-CimInstance Win32_Process -Filter "Name='Runner.Listener.exe'"`→CommandLine 含 `actions-runner-set` 即 Set 身份）；禁按进程名泛杀。
4. **main/PR 航道并发不对称隔离律（白皮书 v2.5 裁决八④成文；v2.13 20261201 升级）**：
   - **`main` 主干航道**：保持 `cancel-in-progress: false`＋「在飞禁 push」（push 前必查 `runs?status=in_progress`），护主树认证绿证与缓存回写不被抢断（20261026 六连 cancelled 判例）；
   - **`pull_request` PR 航道**：PR 顶层 workflow（如 `set-ci-pr.yml`）**必配 PR 级 `concurrency: group: <repo>-pr-${{ github.event.pull_request.number }}, cancel-in-progress: true`**，新推即撤同 PR 过时旧炉，禁落后 N 个 commit 的旧炉霸占双机数小时（20261201 Set PR#96 `#42` 判例）。
5. **frozen-queued 处置序**：run 级 API 滞留 queued（thermal 条 16）＋job 级有 job 永久 queued 堵结论→rerun 403 "already running"→**cancel（202 强制结清）→rerun（201）全量重排**——Windows job 即刻被在听 runner 接走，快于等待数小时（tau run 40224150700 第二幕实证·救回 1h）。
6. **信任缓存 CI 通道**（Set 仓 ea9f300 现役·Main 先例移植）：镜像播种（rm+cp·P9 防陈旧幸存）→指纹 SKIP 构建（`ci_build_live_cached.sh` 双生子·冷编真本不动）→`vo-trust-cache-set-windows` artifact 上传（**20261205 §20 准入裁定·白皮书 v1.11：`always()` 全结局发布部分缓存＋manifest＋侧车随行**；收割方走四门准入 own-md5/60bc 头/注册行/侧车·源炉死透再收·coqchk 对缓存件追溯复核）；**种子 cp 目标 mtime=播种时刻（晚于 checkout）→SKIP 生效机理**；macOS 观察档 job 字节不动（同僚绿证面）。
7. **CI 构建循环早停＋Preflight/Self-heal 双防线（v2.13 20261201 新增·Set PR#96 `#41–#50`/`self-heal #59–#69` 实证）**：①含重件的 CI 构建循环默认首错早停（`BUILD_MAX_FAILS=1`），禁仅记 `fail=1` 空磨 11.5h（`#41` 18min 首红判例）＋跨平台 job 全显式标 `timeout-minutes`（禁留默认 360min 暗帽）；②`preflight` 变动集必走本地 `git diff --name-status origin/main...HEAD`（禁调 PR `/files` 最新 HEAD API 致排队旧 commit 抛 `FileNotFoundError`——`#43–#45`）；③`self-heal` 等控制面脚本上线前必过 `py_compile`/AST 未定义名预检（`selfheal_set.py:188` `NameError`——`#59–#62`）。详白皮书 v1.6 §15–§17、卡 `E-CI-VMCOMPUTE-LETSHARE-FAILFAST-PRCONCUR-20261201`。

8. **涉保护舞步重试环律（v2.18 20261212 新立·20261211-12 收官役七舞直推链 dd2261a→88c7837 全链 restore 收口实证·判例文件 `D:\ComplexAnalysis\attn\_prot_v3c_relaxed_20261210.json`／`_prot_v3c_restore_20261210.json`＝relax/restore 保护面双态存照）**：凡席位执行涉分支保护舞步（relax→push→restore），重试环以**整舞为单位**——每败必复保护（restore＋GET 复验保护在位）再重试，禁半窗态残留跨重试轮；涉保护舞步仍保留升格主会话红线（条款 K NET-HEAL 既有升格条件不放宽）。

9. **取消在飞 CI 节约令（v2.19 20261213 新立·用户令「注定红炉即 cancel·runner 腾窗」·判例炉 49058908719 ShadowKit 缺 star_disc 已判注定红→用户令在飞取消节约·姊妹炉 49014783946 DEP-PRECHECK 毙=6842d85 三依赖件缺同属注定红）**：在飞 run 经机械判据（预检必杀形：DEP-PRECHECK 依赖闭包预检毙／必需模块或符号缺席〔如 ShadowKit 缺 star_disc〕／gate 红面已定谳）判「注定红炉」→**立即取消，不候其烧完自然结论**——`gh api -X POST /repos/<owner>/<repo>/actions/runs/<run_id>/cancel`（POST /runs/{id}/cancel·UI cancel 同效），runner 腾窗即时让给修因后重排炉；**三边界**：①节约取消≠买绿——炉无绿判产出，红因在源侧修毕重发（条款 J 硬闸红保持律不动摇，与「取消绿炉」本质别——绿炉一律不碰）；②不改 S#4 主航道 `cancel-in-progress: false` 配置面——节约取消系人裁动作（带机械杀点），非 push 触发的自动同 PR 撤炉；③注定红定谳必附杀点证据（缺席错误原文／DEP-PRECHECK 判决面），臆测会红不得授权取消。

10. **软复位整合流（v2.19 20261213 新立·防非快进拒·收官役 wave-2 实证提交链 814349d→6842d85→9d3535c→5e985ab→0914145 全 GPG 线性）**：并行会话已推岸（origin/main 前移）而本地尚持未推 commit → 直推必撞 non-fast-forward 拒——**整合四步：本地 `git fetch origin` → `git reset --soft origin/main` → 重 stage 净增量（staged diff 逐项核=净增量·并行会话已落岸的重叠件去重不重推）→ 线性提交（按原粒度重 commit·全 GPG）→ push 即快进**——soft reset 不触工作树，净增量自动回 staging 区，零冲突解决零增量损耗；**禁 merge commit 整合共享主链（线性链撕裂·GPG 签名链断）**、**禁 `reset --hard`（工作树净增量即失）**；整合毕先跑闭包预检（DEP-PRECHECK 递归闭包走查·wave-2 判例族①）再推，防缺依赖件毙炉重演。

## 条款 T · 工作流脚本铸模律（v2.9 20261029 新立——CreateWorkflow 编译诊断三例同坑·卡 E-STAGING-KB55-DWF-CHAIN-AWAIT-USE-SITE-REJECT-20261029）

1. **agent 句柄与 await ask 拆两行（链式写法禁用）**：`agent("名",{...}).ask<T>("...")` 链式无 await 时表达式类型=`Node<T>`（PromiseLike 未决值）——**编译能过，使用点必炸**，且诊断落在使用点词面（`Property 'X' does not exist on type 'Node<T>'`／`Property 'ask' does not exist on type 'Node<...>'`）全不提真因（漏 await）。正形：`const handle = agent("名", { system });` ＋ `const result = await handle.ask<T>("...");` 三例同坑（KB52/KB55×2·20261029）。
2. **编译诊断→真因速查表**：诊断含 `on type 'Node<` → 漏 await；`Cannot assign to ... constant` → 修复环重赋值变量改 `let`；`Cannot find name '<句柄名>'` → 拆分时引用名没跟上。
3. **修复规程**：诊断后禁再 inline 重交（两万 token 重流）——CreateWorkflow 返回的草稿路径（`.zcode/workflow-drafts/<名>.dwf.ts`）**Edit 原位修→`CreateWorkflow { path }` 重交**；字节未变被拒（`script_unchanged`）＝修改未落地保险。脚本正形模版见 KB54（dwfrun-36260383·首炮编译干净）。
4. **在飞 run 改模**：GUI 改 subagent_model＝自动 supersede→新 run id 缓存全导（旧 finished work 零损耗）——主会话照新 id 跟踪·禁 amend/resume/restart（20261029 KB52 用户 GUI 操作实证）。
5. **运行期判决**（ AmendWorkflow/TaskStop 判例族承 thermal 条 26）：零编译定标席默认工作流模式·编译施工席默认 Agent 直派；completed 不可 resume（重派=同 draft path 新发）。

## 条款 U · 并发额度模型（v2.10 20261107 新立——20261105-06 夜间值守额度账沉淀·免费套餐 start-plan·判例源 duty-ledger-夜间值守.md）

**额度四元账（每轮派发前对表，缺一先结账再派）**：
1. **总并发 ≤5**：本会话一切在飞席位（含各流各相）合计不超 5——逐流点名累加（值守口径「额度账：纠偏 2 + i18n 1 = 3/5」体例）；
2. **工作流数 ≤3**：同时活动 workflow ≤3（值守口径「工作流数 2/3」·流结出清即时减记）；
3. **单流上限按余量分配**：单一工作流占用上限＝总并发余量（5 − 在飞他流占用）·分层阵型按余量配型——例：单流 1+2+2=5 合规（顶格占满全额度·此态他流须 0 在飞）；
4. **超限后果规避**：免费套餐（start-plan）额度耗尽（判例 code 1005·20261105 夜）后 provider 侧**无限重试静默死循环**——席位挂死不报错、值守被拖耗；**须规避**＝派发前对表额度·超限即不派·额度耗尽即停跑候额度窗（夜间值守哨同撤·禁守着重试耗时段）；跨套餐切换时点（判例：个人套餐 5 小时限额到点停刀·限额 00:02:29 重置）同按四元账对表。
- **额度账逐轮入值守台账**：唤醒轮报「额度账：流 A n + 流 B m = x/5；工作流数 y/3」·✓合规/✗超限判词必落（20261105-06 值守实录全轮合规体例在卷）。

## 条款 V · rocqwash MCP 审计链优先铁律（v2.11 20261122 用户令——「必须调用：工具链、审计链·rocqwash MCP·vacgen 等」成律）

**凡审计/铸造/盯防/记账/勘形类工作流（无论目标仓），席位与脚本必须优先加载并调用 rocqwash MCP 工具链/审计链**（会话 MCP 注册表 mcp__rocqwash__* 全量·席内 `LocalToolSearch select:mcp__rocqwash__<tool>` 加载后 DeferredToolCall 调用）：

| 面 | 法定用途 |
|---|---|
| net_probe | 波前闸（开局必发·探活+漂移台账） |
| vacgen_generate | 探针铸造正典通道（审计铸造 CLI 直跑=违律） |
| axiom_sweep / tree_audit / statement_probes / numeric_probe | 公理面/树面/语句面/数值面审计实弹 |
| exp_append | 记账正典（actor+batch 必带·idempotent seen-set） |
| gap_cluster | 遥测聚合（cast report todo_seat 家族聚类=分类学迭代弹药） |
| claim_watch / source_fetch / sweep_verdict / release_chain | 盯防/取件/判定/发布链 |

**三条执行律**：①**席内实弹必走 MCP 面**——`world.run` 直跑 tools/*.py 审计工具=违律；②**不适用须如实登记**——三种不适用形（MCP 服务 down〔断连台账判例〕/30 秒响应帽对重型件不适用〔候异步票据面〕/目标面无对应工具）均须在脚本注释+回执【不适用登记】节写明理由与替代形·禁默不作声；③**开发自检面豁免**——`--selftest`/meta 元验证属仓内测试契约（工具文档自述 selftest 停 CLI 侧）·照常 CLI 跑·不属违律。
**判例背书**：416 波 368 发全 MCP 零基建故障（20261122）·wave-3 CLI 惯性被用户质询为设计疏漏（20261121）·axiom_sweep MCP 面实弹首响全绿（20261122·判空壳转实弹）·MCP 断连台账五点+复活实锚+旧 schema 面（判例24）。

## 条款 W · 首动作铁律（v2.12 20261128 新立——席位过度规划零编译第 4 类损耗形态沉淀；dsum 案 1h08m 零编译·手术 run 5cbe13c7）

凡任务书含「编译/验证/修复循环」的席位，派令四件硬保护：①**首动作＝确定性命令**——ask 首行给精确命令（逐字），席位第一动作只能跑它（覆盖规划冲动）；②**有界读**——只准 ±30 行报错上下文，禁长读长规划；③**静默违规线**——规划型沉默超 10 分钟＝违规，值守可杀席重派；④**根治＝首编译做进 world.run 席前机械步**——脚本形状允许时首编译/首验证排在席位 ask 之前，席位只接编译输出进入「修一处→再编→逐轮记录」循环。铸造侧正本=cw-wf-dispatch §〇·八；卡=exp/seat-first-action-zero-compile-20261128（EXP-20261128-0002）。

## 红线律 v2.0 六条（20261008 用户令修订——判据优先·例外登记·闸绑定；v1.0 四条存史于白皮书附录）

1. **构造性律**：语义四禁之零（全局假设/证明放弃/检查弱化〔Unset Guard/Positivity Checking·Obligation 未清〕/经典与选择〔Classical/EM/FE/PI/经典实数〕）——兜底判据＝gate2 内核裁决 `Closed`（词面仅预筛）。例外册：lia/lra 存量冻结不追溯；lra-R/Lra/Reals Require 绝对禁。
2. **Set 承载律（路径 A 全 Set 化·v2.4）**：律二＝路径 A——一切具名构造 Set 承载·谓词位 QltT/QeqT·内嵌位零 Prop 组件·Prop 语句零新铸·登记册冻结存量日落强制·提取四证 4a-4d 随附。〔v2.0-v2.3 细则存照＝白皮书 v2.4 §三律二（born-clean 档／Qlt-in-sigT 存量托管／泄露三通道）——v2.4 起以路径 A 为唯一约束·卡 E-STAGING-LAWA-路径A立为唯一约束登记册冻结-20261024〕
3. **实质律**：使命语句证明体实质推导链（单发空壳违规）·**定义与构造性非平凡定理一律 Defined 透明（能用透明的不用 Qed.——透明化令·用户令 20261112：Qed 保留面＝纯 Prop 证明桥／透明化有实证代价且显式申报·禁默认 Qed 惰性）**·定义 Defined 透明·辅助件豁免·平凡显式申报。
4. **提取执行律**：4a 可提取（差分零失名＋Obj.magic=0）｜4b 可执行（旗舰 RunAlive·concfin 活体堵漏）｜4c 能用（见证内容产出且可独立核验·输出与文档契约逐项咬合·禁 exit 0 充当能用料证·v2.2）｜4d 好用（性能合格线入模块文档·**实测超线＝不合格**·响亮申明仅构成例外登记册受理要件〔申明＋理由＋改进路径＋日落复审四件〕·**无登记之超线不达标＝违规**·v2.3；**`vm_compute` 映射内重算子必以 `let` 单次共享绑定＋纯 conversion 桥接，重复重算属结构性 4d 违规不可豁免·v2.13**）。
5. **诚实接口律**：非可判定前提消解或显式披露（Set 形）·不可证主张 rLPO 归约形登记。
6. **签名稳定律**：改导出签名必出迁移账——下游级联先查账后考古。

交付前自检六动作：①禁词预筛=0 ②SortAlive 零泄露＋词面复核 ③实质律达标 ④Obj.magic=0＋差分 ⑤旗舰 RunAlive（末棒档）⑥gate2 Closed＋双 gate。**例外登记册**：lia/lra 存量冻结｜转换词表桥件 13 定义面｜Qlt 存量灰区禁效仿——无登记之例外＝违规。全表与判例链＝《纯构造性纲领与红线律白皮书 v2.0》（演变/经验/docs/）＋cw-ci-sop §1。

## 经验卡双目录纪律（先检索后动手/后沉淀回填——默认内嵌，20260924 用户令全文）

- **先检索后动手**：遇编译错误/签名不匹配/证明卡点，先 grep `D:\ComplexAnalysis\ConstructiveWorld\演变\经验\检索索引.md` 症状表定位卡号，再读卡全文；同时扫 `D:\ComplexAnalysis\新算法实践\attn\cards\` 的 E-STAGING 系（同名主题可能双目录都有）。
- **后沉淀回填**：索引中没有的新问题立即沉淀新卡（格式照 E000-模板：编号/标题/类别/关键词/报错症状/卡点现象/根因/突破解法/适用场景/关联卡），并发期用 `E-STAGING-WangWW-<slug>` 防撞号，**新卡必须回填检索索引**。

## 1302 击坠处置
- 席位死于 1302 → 不重试派单；磁盘验尸收割遗产（快照/修复账/状态文件）。
- 主会话通道独立存活 → 主会话直修模式接管机械修复链。
- 限流窗过后 → 新席+SUSPEND/快照锚定续建（零重做）。

## 审稿人视角候正登记（v2.4 增设·持续滚动——条款 Q 裁决尺对现行条款的逐条扫描残留项）
- 任务书内嵌模板中的「席」字角色名（编译席/执行席/盯守席/预备席）**限内部文书**——流入提交面的文本按条款 Q 映射（术语表 §4.1 席位保留裁 20261003 已撤销）。
- 派令/广播正文含「落刀/回执/台账/收官/现势」等 §4.5 词面属内部侧合法，但**随文书流转的摘录段**（喂给论文/注释/注册面施工席的引文块）须在派令时即给规范形（条款 Q 双语纪律），禁施工席自行转译（转译失真源）。
- 条款 J「黄档登记放行」域：gate4 REVIEW 黄档的登记放行仅限内部审计面——凡该件流入提交面，REVIEW 项须附评审可见面处置指引（按白皮书 v1.5 §4 映射改写，或补充材料「已知偏差」节披露）——与 cw-ci-sop §6·C REVIEW 处置指引同步。
- 候正条款不即行改文（内部文书侧合法），标记住向、随下次修订波兑现；兑现后本节对应行删除。

## 任务书内嵌模板（复制即用）

```
【包装协议 v2 条款（默认内嵌）】
A. 编译节流与温控包裹：一切编译（含脚本内调用）经 cpu_guard_v3.ps1 包裹（-TempLimit 98）禁裸调；发起前 tasklist 精确口径查 coqc 道数，≥3 则 sleep 60 重试；一轮一件。
R. 温控联动铁律：长循环每轮 thermal_client.ps1 -Polite（优先级申报：编译=high/分析=normal/盯守=background）；读 _THERMAL_LEVEL 必看时戳（>2min=写手死禁盲等）；G3 禁 taskkill；炮间温升>2°C 停。
B. 网络节流：单飞+相邻调用 ≥30s+失败退避 120s 禁连发。
C. 请求合并：机械步骤合成复合命令；独立伤一轮批量修；脚本化代替交互化。
D. 节流旗标：遇 1302/429 写 attn/_RATE_THROTTLE 并 sleep 120s；每批调用前查旗标。
E. 相位：本席相位=<编译重/修复高频/分析轻>；高频相位禁与他在飞席共振；派席间隔 20s（v2.4 用户令，20261003）。
K. 席位定额：当窗总帽=<N>席满载（用户令浮动·v2.5 三档制默认≤5｜00:00-07:00≤6｜≥2频繁编译&等待席≤7）·编译帽≤3恒硬；本席任务切片 ≤1 小时；本席后台运行（run_in_background）主会话零阻塞；完席复核后及时补派保持满载。
N. 第 0 步：开工先经 Skill 工具加载本席对应技能全文＋grep 检索索引任务关键词；前置读单 ≤<N> 分钟预算，超量拆预备席并行消化交提要。
O. 派令纪律：first-lock-wins（先合法立锁者续作）；同派令禁重复派变体；mid-flight 改令 SendMessage 直达待显式承接；锚值一律六字符。
P. 路径申报：本席全部产出文书落位=<绝对路径>；改落位须在文书首行申报实际路径＋原因。
Q. 用语映射：产出物流入提交面（论文/库件注释/注册面）时按术语表 §4.5＋白皮书 v1.5 映射改写（落刀→修改/回执→执行记录/席→修改者·核验方/收官→收尾/现势→当前版本）；条款引用一律规范形＋卡号双层；裁决尺=「mathlib/CPP 评审读到是否观感不适或暴露内部工作流」。
F. 窗限：当窗实测值=<N>；本席为第 <k> 席。
G. fail-loud：失败要响禁静默降级；降级显式+升级方向；计划vs实绩对照响亮；编译失败报错原文；勘误升格登记。
H. 公理卫生：新件/换体 Require 面禁带 Lra/Psatz/Reals/CDR/FE/Micromega（洁净替代=Z域 Lia/Q域 Lqa，E951 配方）；涉 .v 施工必跑 gate1 毒 token 守卫（scripts/gates/，命中停刀候裁）；波收口过环境级第五证（全树 coqchk -o＋gate2 判 Axioms:<none>）；拆分波停写令+候写确认双闸；SW2 全字面 export＋魔数双证。
I. 注释卫生：头注五字段齐备＋62 禁词零＋主支禁写三类零（过程流水/更新日志/超标头注——白皮书 §2/§4）；交付方预清洗义务（禁流水账头注转嫁收编方）；涉注释修订必走清洗波工艺（逐件手工 Edit 级禁盲 sed/只动注释区零语义/E949 级联分批）。
J. 硬闸红保持：CI 哨兵硬闸（gate1-gate4）exit1 咬合禁降级黄档/continue-on-error 换表面绿；判红先辨存量红/新伤红（父 commit run 同位同因对照）；绿唯一来源=存量清偿后自然翻绿；前置闸夭折连带红不构成下游域指控。
L. 单写者锁协议：共享主件落刀必走锁纪律五弧（noclobber 独占创建→读回 self→周期抽读→失锁自让→收口改名留痕禁静默删锁）；他席活锁零触碰（孤儿判死三证/僵尸锁三证·主会话仲裁改名留痕）；领地申报（自建沙箱+禁碰清单）；挂起走挂起账唯一取件；宿主回收后按 R 版恢复制重铸任务书（死席遗锚改名留痕）。
M. 切片预算：全程发数预算=<N>发，恰尽即冻结交棒（四件套=正本 md5＋进度账行号＋入口指针/预置修复＋遗物清单，附执行记录）；量级超限判越单切片量级拆片重派；同一块任一时刻恰一席持笔；一切引用以开工盘面实测为准（反陈旧锚）。

【红线律 v2.0 六条（默认内嵌·违反即拒收·正本＝纯构造性纲领与红线律白皮书 v2.0）】
1. 构造性律：语义四禁之零（全局假设/证明放弃/检查弱化/经典与选择）——兜底判据=gate2 Closed（词面仅预筛）；例外册：lia/lra 存量冻结不追溯。
2. 律二 Set 承载律（路径 A 全 Set 化·v2.4）：一切具名构造 Set 承载·谓词位 QltT/QeqT·内嵌位零 Prop 组件·Prop 语句零新铸·登记册冻结存量日落强制·提取四证 4a-4d 随附。
3. 实质律：使命语句证明体实质推导链（单发空壳违规）·**定义与构造性非平凡定理一律 Defined 透明（能用透明的不用 Qed.——透明化令·用户令 20261112）**·定义 Defined 透明·辅助件豁免·平凡显式申报。
4. 提取执行律：4a 可提取（差分零失名＋Obj.magic=0）｜4b 可执行（旗舰 RunAlive）｜4c 能用（见证内容产出且可独立核验·禁 exit 0 充当能用料证）｜4d 好用（性能合格线·实测超线＝不合格·响亮申明仅为登记受理要件·无登记之超线不达标＝违规·v2.3；`vm_compute` 映射内重算子必 `let` 单次共享绑定＋纯 conversion 桥，重复重算属结构性违规不可豁免·v2.13）。
5. 诚实接口律：非可判定前提消解或显式披露（Set 形）·不可证主张 rLPO 归约形登记。
6. 签名稳定律：改导出签名必出迁移账——下游级联先查账后考古。
交付前自检六动作：①禁词预筛=0 ②SortAlive 零泄露＋词面复核 ③实质律达标 ④Obj.magic=0＋差分 ⑤旗舰 RunAlive（末棒档）⑥gate2 Closed＋双 gate。例外登记册：lia/lra 存量冻结｜转换词表桥件｜Qlt 灰区禁效仿——无登记之例外=违规。

【经验卡双目录纪律（默认内嵌）】

【经验卡双目录纪律（默认内嵌）】
先检索后动手：遇编译错误/签名不匹配/证明卡点，先 grep ConstructiveWorld\演变\经验\检索索引.md 症状表定位卡号再读卡全文；同时扫 attn\cards E-STAGING 系（同名主题可能双目录都有）。
后沉淀回填：索引没有的新问题立即沉淀新卡（照 E000-模板，并发期 E-STAGING-<批次>-<slug> 防撞号），新卡必须回填检索索引。
```


## 条款 P2｜双翼对进律（20261016 用户令立律·S03 甲乙对进 founding pattern 正典化）

大模块洗波（单模块 ≥50 站或 ≥5,000 行）默认**头侧＋尾侧同时对进**：甲席自文件头侧顺向洗、乙席自尾侧逆向洗、相向收敛于中段——吞吐 ×2。铁律五条：①**分区铁律**：两翼编辑区严格互斥（各守包/片界·禁止越界改对方域——S03 血训：越界即 162 交叠 hunk 死局）；②**同祖底本**：两翼自同一冻结底本拷贝出发（底本 md5 双翼同锚）；③**会师拼接**：中段会师点取语句边界·终件＝甲头段＋乙尾段机械拼接（prefix+suffix concat·语句边界切割·免三路 merge）；④**梯代一致**：两翼验证世界同代（翼代/树代各自内洽·落装前必过树代复验——world-gen 律 P0 项）；⑤**中段收官**：会师后残余中段由后到席（或合流席）单道清偿·两翼台账（逐站/逐式/消费位）随交割包移交。小件（<50 站）不适用（协调成本＞收益·单席直洗）。


## 条款 W · Main CI AUTO_BASE 三坑与基线栈纪律（v2.16 20261208 新立——Main 上岸波 run#153/#154 fail=12 定谳·5721a34 修复·run#155 success 收官实证）

凡派发/诊断 Main CI（coq93.yml＋parallel_build.sh AUTO_BASE 基线栈）三禁：①**GITHUB_TOKEN 不自动入进程 env**——yml env 块未显式映射 `${{ secrets.GITHUB_TOKEN }}`＝AUTO_BASE 死代码（每炉 `PBLD-GEN: no base`·假性全量冷编）；②**base 查询须按 workflow 过滤**——辅助炉（triage watch/self-heal/probe）同 HEAD success 即 BASE==HEAD 强制清空缓存（第二死路）；③**§20 种子回流 vo mtime 盲区**——artifact 解压 vo 恒新于 .v→mtime 兜底对改过的旧件永不失效→陈旧代逃编译且零错误文本（假绿第五形态候选：SKIP 面"绿"而源面陈旧）——失效面恒走 base 生成失效·mtime 只许 fail-loud 降级。伴随律：fail>0 lane 日志尾 25 行上抛主日志＝出证面常态（零错误文本不可诊断）。详＝白皮书 §21.14＋CI_Main v1.9 判例⑬⑭⑮。


## 条款总目（20261115 自描述压缩迁入·逐字保留·不损失内容）

ConstructiveWorld 多席位派发协议 v2.10——并发墙对策全套条款（**温控包裹铁律条款R：一切席位&脚本的一切编译必经 cpu_guard v3 包裹+档位联动·防热过载宕机·用户令20261006 立律·含双车道双槽位调度制 -Reg 分道**/席位帽三档制条款K（默认≤5｜凌晨00:00-07:00窗≤6｜≥2频繁编译&等待席≤7）＋双席满载制·席位循环制（席毕→验收→补缺）/编译≤3节流先查后编/网络单飞30s间隔退避/请求合并复合命令/全局节流旗标/相位错峰20s/窗限试探/席位帽弹性双轨制〔总帽按用户令浮动·编译帽≤3恒硬〕满载轮补后台零阻塞）＋第 0 步加载条款 N（每席开工 Skill 工具加载对应技能全文＋grep 检索台账＋读单预算制）＋派令纪律条款 O（first-lock-wins/同派令禁重复派 R 变体/派令唯一性自查/mid-flight 改令即达/锚值六位/扫验 provenance 律）＋文书落位路径差申报条款 P（含绝对路径律）＋提交面用语映射义务条款 Q（产出物流入提交面按术语表 §4.5/白皮书 v1.5 映射改写·判例引用规范形＋卡号双层）＋单写者锁协议条款 L（锁纪律五弧/孤儿判死三证/僵尸锁三证改名留痕/R 版恢复制/挂起-恢复弧/领地申报）＋切片预算与冻结交棒条款 M（发数预算恰尽即冻/量级定谳拆片/冻结交棒四件套成熟体例〔正本md5/进度账/入口指针/遗物清单·741→800九棒验证〕/反陈旧锚）+ fail-loud 响亮执行条款 G（失败要响禁静默降级）+ 公理卫生条款 H（新件禁带公理壳线/gate1 守卫强制/Born-clean 环境断言/拆分波停写令双闸）+ 注释卫生条款 I（头注五字段/主支禁写三类/交付方预清洗义务/清洗波工艺）+ 硬闸红保持条款 J（CI 哨兵 exit1 禁降级黄档换绿/存量红新伤红父 run 同位同因判据，20260925 用户令立律）+ 三面掘进阵型条款 R'（大模块消解标准阵型：头部编译线/中尾零编译交割账/增援探针预铺接力/预算届满交棒制·边界硬隔离律·写权矩阵显式律·预勘-炮证闭环攻守同盟）+ 双翼对进律条款 P2 + 并发额度模型条款 U（v2.10·免费套餐 start-plan·总并发 ≤5·工作流数 ≤3·单流上限按余量分配·超限=provider 无限重试静默死循环规避）+ 取消在飞 CI 节约令与软复位整合流（v2.19·条款 S#9/S#10·注定红炉 POST /runs/{id}/cancel 即断腾窗·reset --soft 重 stage 净增量线性提交防非快进拒）+ 红线律 v2.0 六条与经验卡双目录纪律默认内嵌。派发任何席位、写任何任务书、发任何派发广播之前加载本技能，把条款 A-Q/R'/P2/U 与两组纪律默认内嵌进任务书与广播。

（迁入注沿革已迁出：详 `references/version-lineage.md`——沿革全史·按需读。）

## EN summary

Clauses A through V counter concurrency walls when many agents run at once: compiles are throttled behind a thermal guard, network calls run single-flight with backoff, and requests merge or stagger by phase. Execution discipline covers fail loudly, axiom and comment hygiene, retaining hard-gate reds, quotas with full-load rotation, and a single-writer lock protocol. Slice budgets pair with frozen handoff, and every task order embeds the six-item redline law by default. An in-flight CI run already doomed red is cancelled at once (POST /runs/{id}/cancel) to free the runner window, and after a parallel session pushes to main, a local `git reset --soft origin/main` re-stages the net increment into a linear commit that pushes fast-forward. Load it (`cw-dispatch-protocol`) before assigning any agent, writing any task order, or broadcasting any assignment.

## description 迁入存照（20261215 压缩前全文）

ConstructiveWorld multi-agent tasking protocol (the `cw-dispatch-protocol` v2.10 line) for concurrent-wall countermeasures. Clauses A through V: compile throttling with thermal-guard wrapping, network throttling with single-flight and backoff, request merging, phase staggering, window probing, fail-loud execution, axiom hygiene, comment hygiene, hard-gate red retention, agent quotas and full-load rotation, single-writer lock protocol, slice budgets with frozen handoff, step-zero loading and reading budgets, assignment discipline and collision prevention, document placement path declaration, submission-surface wording mapping, thermal linkage, three-face advance formation, runner lifecycle and cross-machine CI cooperation, in-flight CI conservation cancel, soft-reset integration flow, workflow-script minting law, concurrency quota model, and rocqwash MCP audit-chain priority. The six-item redline law and the experience-card dual-catalog rule are embedded by default. Load before assigning any agent, writing any task order, or broadcasting any assignment.

### 增订（2026-12-23·RX-22 摘要）：guard 树管道挂死律
凡 driver 包 guard/coqc 编译树禁 `subprocess.run(timeout=)`——帽杀只杀直子·挂起孙进程持管道→run() 永久阻塞（45min 零进展假活案）。正形=Popen+communicate(timeout)+taskkill /F /T /PID+二次 communicate 兜底；driver 副本闸值（LoadLimit 等）必与现行裁定同步后复飞；冒烟验证用案发同件。实证=EXP-20261223-0001。
