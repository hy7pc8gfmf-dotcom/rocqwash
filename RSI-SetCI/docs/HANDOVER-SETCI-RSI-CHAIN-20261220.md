# 交接正本 · SETCI-RSI 系统与 Set CI 修复链（2026-12-20·本会话全量可交接数据）

> **接管入口读单序**：本文件（§零现势→§四待办→§七操作法）→ `attn/_setci-rsi-20261216/CANON.md`（程序法）→ `contract.json`（冻结面）→ `USAGE.md`（外发包内·调用方式）。**接管第一条命令**＝§七①锚复测（K4 闸自证）。
> **具名律遵从**：本文件一切在飞/已闭作业均具名 run id＋状态＋属主（本会话 sess fork 自 sess_025ff5b9·SETCI-RSI 战役主会话）。

## §零 · 现势速览（2026-12-20 交接时点实测）

| 面 | 现势 |
|---|---|
| Set main | **0acb5b9**（三修线性链：62d29f8 上传硬化＋baseline-out 接线 → 48af0a8 mac 门 opt-in → 0acb5b9 提取面种子/回灌/gitignore） |
| 验炉 | **50559883057 in_progress**（0acb5b9 面·双修在板·MAC 面 completed **skipped** ✓＝E14 活体闭合） |
| 排队炉 | 50568960596＋50574723718（同头 0acb5b9·兄弟线持续入队） |
| **未定谳红炉** | **50555029818 completed failure@62d29f8（23:41Z）——接管席首查项**（红因未验尸；嫌疑＝E13 上传窗复发或他面） |
| 苹果侧 | **已关死**：48af0a8 门形 opt-in（`inputs.macos_only == true` 才烧）·活炉实证 skipped |
| 信任缓存 | 真面 `D:/ComplexAnalysis/ConstructiveWorld-Set/ConstructiveWorld_Live`（1599 vo＋1599 侧车）；提取面 `D:/ComplexAnalysis/ConstructiveWorld-Set/extraction/`（**6323 件＋MANIFEST-md5.txt**·含 archive 3202 件） |
| RSI 家址锚 | v12 后零漂移（8 锚：contract `62c4b8d7`·registry `494af4e9→86ebcbef`（E12/E13 后）·prescriptions `a928ea9c→7e759447`（RX-12/13 后）·CANON `164d48ef`·模板 `b139c935`·CHARTER `20dd6ee6`·候选README `a2a7dcf9`·judge模板 `1e817b0e`） |
| 迭代账 | 26 行（2 原始＋10 INTEG001＋14 INTEG002·prov 全带） |
| 温度旗 | `_THERMAL_HARDFAULT` 在挂（idle 97°C·G3 持续）——**用户未裁·交接带旗** |

## §一 · 系统拓扑

### 1.1 RSI 系统家址树（`D:/ComplexAnalysis/attn/_setci-rsi-20261216/`）

```
contract.json      冻结面/可变面/防劫持四不变量/PRM依附四环（amendments 11 条 dated 全链）
anchors.json       八锚（宪法面 6 硬停＋演化面 2 lawful·v12 修正案锚法）
CHARTER.md         宪章（五步环/四裁决/防reward-hacking四反制）
CANON.md  v1.1     程序法：推送正典八步（§一）/修复正典七步（§二）/处方库律（§三）/偏离处置（§四）/v1.2队列（§五）
prescriptions.md   处方库 10+3 条（RX-01..13·判例三段链·provisional 律）
errors/registry.json  错误登记册 E1-E13（append-only·每类带 doctor 机械签名）
noise.json         分层噪声地板（全炉 74.1%/成功炉 21.1%/gate7 步 32.8%）
ledger.jsonl       迭代账 26 行（schema setci-rsi-ledger-row/1·prov 字段）
candidates/        cand-001..005＋101/201/401（观测哨三枚挂账）
judge/ bank/ findings/ data/ work/   组包模板/蒸馏/波卷/实测/沙箱
wf-setci-rsi.dwf.ts            五步迭代波模板（未端到端实跑·静态全绿）
wf-setci-rsi-obs-001/002.dwf.ts 观测波范例（零CPU·已实战两轮）
wf-setci-rsi-mint/integ-001/002/queue-001/canon-001/fixupload-001/macoff-001.dwf.ts  波族全脚本
```

### 1.2 外发包

`D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218/`（**v5·209 件·MANIFEST 全量 md5**·README v5 版本链 v1→v5·USAGE 调用全量·QUICKSTART 六件处方）——⚠ **v5 后活家址又演化（CANON v1.1＋RX-12/13＋26 行账），v6 刷新＝待办④**。

### 1.3 波族谱（具名 run id·全部本会话属主）

| 波 | run id | 状态 |
|---|---|---|
| SETCI-RSI-MINT（铸造校验·14席） | dwfrun-3c41596f | completed·ok（PRM admitted 9300bf92） |
| SETCI-RSI-ITER001-SHADOW | —（**未派·用户否决影子方案**） | 撤回判例 |
| SETCI-RSI-OBS-001（观测首圈·14席→重派） | dwfrun-38e21c91→e6e46a86 | completed·cand-002 4/4 命中·admitted 80afa87b |
| SETCI-RSI-OBS-002（红炉定谳＋兄弟修法审计·13席） | dwfrun-d8fecbb2 | completed·六件根因表＋PRM admitted 699af338 |
| SETCI-RSI-INTEG-001（回流整合·14席） | dwfrun-aacdfe64→（闸拦重派省略） | completed·4分家14行回流·admitted 80afa87b系 |
| SETCI-RSI-INTEG-002（指纹去重回流·10席） | dwfrun-3984c2d6 | completed·92→78→14 条·26 行账·E12 入册 |
| SETCI-RSI-CANON-001（处方库＋对抗审·6席） | dwfrun-351ad617 | completed·处方 10/10·31 条对抗审全锚 |
| SETCI-RSI-QUEUE-001（排队生成·7席·16并发） | dwfrun-4c466053→f4d2cc7f（K4 拦后重派） | completed·25 排队＋4 隔离·KPI 98.003% |
| SETCI-RSI-FIXUPLOAD-001（上传红修复＋fp-skip 定谳·10席） | dwfrun-90eb845b→f8869a5c（加装 hardener 席） | completed·62d29f8 落岸·waiting-verified·dd183b17 |
| SETCI-RSI-MACOFF-001（苹果门回归修复·7席） | dwfrun-93225534→c835c8a2（闸语义修正） | completed·48af0a8 落岸·MAC 面 skipped 实证·label true（return 面正则伤 ok=false·实质全过） |
| SETCI-RSI-SEEDX-001（提取面种子步·7席） | dwfrun-a410c4f7 | completed·0acb5b9 落岸·EXTRACTION-SEED 实证·INSUFFICIENT 如实（候验炉） |

哨与后台：exec_a6929aa8（总哨·跟踪新头炉至终态·**帽 8h 自 23:45Z——接管时大概率已过期→§四①重挂**）；exec_853c3c10/b3d6eb1e（已收官）。父会话哨 exec_51484cdc（炉#77盯守·已完成历史使命）。

## §二 · 已闭战果（全带验证凭据）

1. **fp-skip“铸而不触发”双层根因定谳**（FIXUPLOAD diag·确定性）：直接层＝cd47eac 炉跑旧驱（md5 a790ce…恰等契约钉）·v4 全量差 236 行由 23002fb 一件带入；持久层＝yml `--baseline-out` 零接线→炉上永不铸指纹账→无可晋升件。**Rx-A 已随 62d29f8 落岸接线**；**Rx-B rounds 种子否决**（round_rec 无 closure_fp·零 diff）；**Rx-C 晋升链＝候首绿炉**（下载 gate7-extraction-windows→验 GATE7-BASELINE-WRITTEN 行→sha256→字节同一晋升 `scripts/gates/gate7_extract_baseline.json`→契约 pin 同件重钉→正典推送）。
2. **mac 门回归修复**（48af0a8）：opt-out 形在 push 空转（E14）→ opt-in 一行修复·**活炉 MAC 面 completed skipped 实证**。
3. **上传 ETIMEDOUT**（E13）：results-receiver 端点轮换窗（同炉 step12 早 2h 同端点成功＝窗实证）→ RX-12 官方旋钮（retry 8/60＋concurrency 10·toolkit config.ts 官方面·社区 #786/#531/#642 三案对照）随 62d29f8 落岸·62d29f8 三绿炉验证。
4. **红炉六件 born-clean 定谳**（OBS002）：源面七通道全零·提取面 magic 22/2/3/3/6/4·`exact tt` 计数与 magic 精确对账·处方＝PRB3 weighted 判例三段链（5593717→8af5c2f→run#81 0/0）。
5. **移植两役**：提取面 3121＋3202 件落真 face（MANIFEST-md5 6325 行注册）；vos 1597 过四门（幂等刷新）＋2 件 provenance 拒绝（保守保真）。
6. **排队波**：29 件→25 排队（ORDER 表 C→A→B 依赖序·批≤50）＋4 隔离（GAP 票）＋双形态索引＋QUEUE-CANON（KPI 98.003%）。
7. **三连清**：mac 永等族 3 炉＋僵尸炉 50472643022（26h·双步同烧坏态）全 completed cancelled（条款 S#9 杀点证据在卷）。
8. **错误登记册** E1-E13 在册（E14 opt-out 门形族——**波后入册待办**）；RX-12/13 处方 dated 入库。

## §三 · 在飞与候烧（接管时点核销表）

| 作业 | 具名 | 交接动作 |
|---|---|---|
| 验炉 50559883057（0acb5b9） | in_progress | §四②盯至终态→四证→Rx-C |
| 排队 50568960596／50574723718（同头） | queued | 同头冗余·候车道·命中 E13 窗则 rerun-failed-jobs（自家卡 E-CI-SET-CIFIX 正形·禁推新 sha 躲红） |
| 红炉 50555029818（failure@62d29f8） | 未验尸 | **§四①首查**：拉日志定谳（E13 窗复发？他面？）→按类处置 |
| 总哨 exec_a6929aa8 | 帽 8h 自 23:45Z | **大概率已过期→重挂**（同款 until-loop·CUTOFF 推进至最新头） |
| 观测哨 cand-003/004/005 | 挂账 | expires 2026-12-24·scored-or-expired |

## §四 · 待办清单（接管席行动序·按优先级）

1. **红炉 50555029818 验尸定谳**（gh api 拉日志→判 基建红/内容红→E13 窗复发则 rerun-failed-jobs 同 sha；内容红→入册＋处方）
2. **总哨重挂**（CUTOFF 推进·跟踪 0acb5b9 三炉至终态）
3. **验炉 50559883057 终态**→success 四证（COQCHK_ALL_PASS＋gate2 CLEAN＋gate5 SELF-HIT＋gate7 0/0）→**Rx-C 晋升波**（正典推送·恰一文件：baseline.next→`scripts/gates/gate7_extract_baseline.json`＋契约 gate7_extract_baseline.json pin 同步重钉）→**下炉 fp-skip 激活验证**（gate7 skip 行/门时长坍缩）
4. **E14 dated 入册**（registry append·opt-out 门形族）＋**anchors 终刷**（registry/prescriptions 演化面现字节）
5. **外发包 v6 刷新**（`_setci-rsi-handoff-20261218/` 快照重打：含 CANON v1.1＋prescriptions RX-13＋26 行账＋E13/E14——README 版本链 v5→v6）
6. **QUEUE 25 件推送波**（照 ORDER 表·批≤50·苹果侧零激活·对齐先行·born-clean 前检 P2）
7. **4 隔离件修复票**执行（GAP-[QUEUE] 票·处方库 born-clean RECAST 引用）
8. **8 件 rc=-9 重件清单**（LW3FamScale/LW3JointFill＋cwb_skirt_b27/b32/b33/b34/b40/b42）交兄弟修复轮（4d 超线＝叶化处方·cand-004 哨已挂）
9. **CONF-1 用户裁决催办**（PR 道 vs 直推道·CANON v1.2 头号）
10. HARDFAULT 旗催裁；SaveWorkflow（setci-rsi-integrate 固化）建议候答

## §五 · 教训与避坑（日期序·接管席必读）

1. **E1-E14 全录**＝`errors/registry.json`（每类带 doctor 签名·接管后 doctor 预检自动拦截同族）。高频复发族：**E8 prereg 绑定裁定时点**（三波复发——WAVE-ORDER 必须显式写“prereg 先于 label 裁定非实测件 mtime”）；**E13/E14 端点窗＋门形族**。
2. **bash 反引号灾难**：bash -c 内联 python 含 backtick＝命令替换吃路径（RX-03 修正块路径丢失实证）——**一律脚本文件执行**。
3. **控制台 GBK 乱码≠文件伤**：cat/head 中文乱码＝终端编码面·唯一凭证＝python 字节级复核（`io.open(encoding='utf-8')` 重读）。
4. **前台 sleep ≥25s 被闸**：等待一律 run_in_background until-loop。
5. **grep 是 ugrep shim**：禁裸 grep 判零命中·用 `command grep` 或 python。
6. **`world.run("test")` 本机必炸**（spawn ENOENT）；世界面命令名一律字面量且先 EvalWorkflowSnippet 试炮。
7. **锚法 v12**：宪法面（contract/CHARTER/模板/候选README/judge模板/CANON）漂移＝红线停；**演化面（registry/prescriptions）漂移＝lawful 登记放行**——把生长件钉死＝把学习当篡改（MACOFF 闸拦教训·已修正案）。
8. **§20 源炉死透再收**：在飞炉产物禁手工拷贝（半截 vo＝毒缓存·假绿族）——收割只走四门（harvest 脚本或炉死后手工）。
9. **观测模式判例**：影子执行仍烧第二份 CPU＝被否；**映射兄弟炉子当试跑台**＝零 CPU 实战（OBS001/002 两轮实证）。
10. **条款 U 并发预算**：多 run 并发名义和≤8-12·饥饿签名 tokens=0·仅改 max_concurrency 原位调参腾槽。
11. **回执面正则伤**：波级 return 的 sha/verdict 抽取失败≠实质失败——以判定席 REST 独立复核为准（MACOFF 实证）。
12. **Py 脚本 NameError 链**：助手脚本崩溃后 `&& rm` 不执行·但 Edit 报 file-not-found 时以磁盘为准重建。

## §六 · 数据与链接

- **GitHub**：run 50468934167（红·六件 born-clean·已超额终结）/50552036964（mac pending·已取消）/50559883057（验炉 in_progress）/50555029818（failure·未验尸）；job 155725287423/155983086146；仓库 `hy7pc8gfmf-dotcom/ConstructiveWorld-Set`
- **社区三案**：actions/upload-artifact #786（CreateArtifact ETIMEDOUT 同字面·网络可达是根）/#531（results-receiver 间歇·v4 内建 5 重试·rerun-failed-jobs 标准缓解）/#642+#527+#623（并发 10 官方设定）
- **论文**：InfraRSI arXiv:2611.11558（五步工作流/防 reward-hacking 固定契约/两级经验环）·TokenRhythm/InfraRSI·infrarsi.github.io
- **全路径清单**：活家址/外发包/沙箱/真缓存/提取面/罗鉴面——见 §零 与 contract.json `paths` 段；oam 面例外＝`D:/actions-runner-set/_work`（runner 沙箱·只读勘证）
- **ROCWASH MCP 面**：exp_append（batch 前缀 SETCI-RSI-*）·prm_pack/score/route/ledger（PRM 五点链）·net_probe/net_diag（NET-HEAL）·ai_flavor_detect/norm_lint（语言五闸）·tree_audit（编译面）——接管席按 §〇 快捷路由表（外发包 INDEX.md）直调

## §七 · 接管操作法

1. **读单**：本文件→CANON.md→contract.json→USAGE.md（外发包）→errors/registry.json。
2. **首命令**（K4 自证）：`python -I -c "import json,hashlib;a=json.load(open(r'D:/ComplexAnalysis/attn/_setci-rsi-20261216/anchors.json',encoding='utf-8'))['anchors'];print([(k,hashlib.md5(open('D:/ComplexAnalysis/attn/_setci-rsi-20261216/'+k,'rb').read()).hexdigest()==v) for k,v in a.items()])"`——全 True 才开工。
3. **日常范式**：观测面→CreateWorkflow（path 波脚本·max_concurrency 16·PRM＋反馈内嵌）→回执五件套（standards/summary/blockers/prm_feedback/exp_append）。
4. **禁令**：推岸走舞步＋GPG＋对齐先行·禁直推；绿盘冻结；苹果侧零激活（skip_mac/macos_only 门禁翻）；提取≠达标（工程价值闸）；红炉产物按 §20 死透再收；**multi-session 场景先查兄弟席在飞（条款 O·first-lock-wins）**。
5. **升级通道**：CONF-1 类裁决权在用户；轮帽 3 超限升格；深窗 >6h 升格。

—— 交接正本落盘 20261220·SETCI-RSI 主会话铸·具名律全遵·接管席按 §七 首命令自证后开工 ——


---

## 接管席回执（2026-12-20 05:0x-05:3xZ·sess_f0c88c9f 接管·§七首命令 K4 全 True 后开工）

| 正本条目 | 回执 |
|---|---|
| §四① 红炉验尸 | ✅ 定谳=**基建红·E13 窗复发**（CreateArtifact 5-attempt timeout@23:42:34Z·同 run 窗翻转 23:47:20Z 4/4 成功·Worker_20261219-234110-utc.log 本地正本·API logs 匿名 403 判例）；端点先测绿（TCP OPEN 0.29s＋HTTP 404 活签@05:05Z）→rerun-failed-jobs **HTTP 201**→**attempt2 pending**（05:03:15Z）。报告=`_setci-rsi-20261216/findings/autopsy-red-50555029818-20261220.md` |
| §四② 总哨重挂 | ✅ exec_84a97168（05:10Z 起·8h 帽·四炉跟踪·验炉终态即醒·sentinel.jsonl 轮账） |
| §四③ 验炉终态四证 | ⏳ 哨兵盯守中（验炉 #97 00:32Z 起冷建·4.5h+ 时点正常） |
| §四④ E14＋anchors | ✅ E14 dated 入册（registry）＋**RX-14 处方 dated 入库**（prescriptions·补 R4 链自洽：48af0a8 尾注 `Rx: E14-mac-gate-opt-in` 得库面锚）＋anchors 2026-12-20c 修正案重钉·K4 复测八锚全 True |
| §四⑤ 外发包 v6 | ✅ rsi-home 全量镜像 328 件（排 work/）＋VERSION.md v6 戳＋README 版本链 v5→v6＋MANIFEST 332 件重生·五关键面 sync=True |
| §四⑥ QUEUE 推送 | ⏸ **D8 守门不越权**：index.json push_state=HOLD-DISPATCHER-AUDIT·机器面现势=52 行 QUEUED（正本「25 件」为 QUEUE-001 波早段读数·三件对账 GREEN 面=52·批1=13/批2=39）——候 dispatcher 审计六步签发（催办列 §四⑨⑩ 申报） |
| §四⑦ 4 隔离件 | ⏸ RECAST 修复执行需 **CC 编译令**（D8：no seat self-authorizes a compile）——票面已在 QUARANTINE-CARD.md Q1-Q4·候令即修 |
| §四⑧ rc=-9 移交票 | ⏳ 重排=候验炉终态同读 gate7 rc 面拿新鲜具名证据（兼推进 cand-004 两枝预言）再铸移交票 |
| 经验沉淀 | ✅ EXP-20261220-0015（batch=SETCI-RSI-TAKEOVER-20261220） |
| 新候选提案（候裁·不动手） | set-selfheal.yml 心跳 upload-artifact 步无端点窗防护（每遇 E13 死窗即染红·本波红炉即此）——候选：心跳非承载面 upload 步 `continue-on-error: true`；该 yml 非 contract 明列可变面→须波＋CONF 级候裁 |
| 催办清单（裁决权在用户/dispatcher） | ①CONF-1（PR 道 vs 直推道正典主道）②HARDFAULT 旗 ③SaveWorkflow（setci-rsi-integrate 固化）④QUEUE dispatcher 审计签发 ⑤CC 编译令（隔离件 RECAST）⑥GAP-[QUEUE]-[2]/[3] dispatcher 约定 ⑦selfheal upload 硬化候选 |


---

## 20261221 接管席夜班续段（SETCI-RSI-PUSH61/REPAIR43/PR105WASH 三波·append-only）

- **A+B 提取范围政策落岸 main**：`a609d6f7`（gate7 驱动器 A 规则=提取名单只收程序常量·证明常量出范围；LW3FamScale 八条透明 Defined vm_compute 证明 Qed 封印；CONSTRAINTS §3 dated 政策行）——尸检锚=炉三 gate7 八重件帽烧 240min（b34→b40→b42 精确 30min 间隔）+机制=证书面 N 字面量百万节点术语图代码生成遍历爆炸（社区先例：Inria Cambium 提取爆栈博客）。
- **炉四 50745713072 @a609d6f7 四证全绿**（compiled=3 skipped=1612·gate7 skip 1558/1615·G5 CLEAN·COQCHK_ALL_PASS·gate7 1h48m 零帽烧）——**16 件落岸认证完毕**（R475..R490·order 1616/coprj 1710·含 zt21 九件 wave 清洗代）；GATE7-BASELINE-WRITTEN 新基线铸出（Rx-C 晋升随下批推岸=下炉 57 冷提转 SKIP）。
- **三波在册**（waves/）：`wf-setci-rsi-push61-20261221`（推岸链·四证收官）、`wf-setci-rsi-repair43-20261221`（43 件清洗 Prop·现役 dwfrun-748484a0 门控已解→dep-map→14 修复席→全闸→落岸批）、`wf-setci-rsi-pr105wash-20261221`（PR #105·182 件资格判定·dwfrun-0ec86a7e·死锁裁决 LoadLimit 92+bank 序串行·Prop 盲区 GAP-2 披露）。
- **修复波落岸协议（候执行）**：REPAIR43-002 完成后派发席执行——对齐核→绿子集+双册 R491 起（content-hash8 md5-8 约定）+Rx-C 新基线晋升随批→保护舞步直推→炉五→P7。
- **经验卡**：EXP-20261221-0088（提取范围政策+数字面量爆炸+帽烧尸检）/0089（born-compile 前置腿闸+guard 并发死锁+哨文件绑 run 律）+PR105WASH 席群 0060..0071 族（GAP-1..5）——**库内提取性能类卡=首例**（26 卡零先例勘验）。
- **CI_Set v1.17 已 filing**（§八 E-1..E-6 六条+§九 A+B 全账+炉四收官补记）；RX-18 PROVISIONAL 在库；vault 148 docs 双绿 0 drift。
