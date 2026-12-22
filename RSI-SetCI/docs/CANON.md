# CANON · Set CI 推送与爆红修复正典（v1.1·2026-12-19·波主铸·承对抗审 31 条勘）

> **正典律**：一切 Set CI 推送走 §一；一切爆红修复走 §二。**偏离正典＝违规**——未经 dated 修正案登记的偏离，观测哨/审计席判 偏航/假绿。修法必须引用 prescriptions.md 处方；**禁自由发挥**。正典自身修订只走 dated 修正案＋anchors 重算。
> **裁决序**：红线律白皮书（正本 `D:/ComplexAnalysis/规范术语/纯构造性纲领与红线律白皮书-v2.0-20261008.md`·CI 操作面白皮书 `D:/ComplexAnalysis/ConstructiveWorld-Set/docs/ci-ops-whitepaper-universal.md`）＞ contract.json ＞ 本 CANON ＞ 单波 WAVE-ORDER ＞ 席位 ask。
> **多会话律**：first-lock-wins（条款 O 同形）——同主件多席对撞，先合法持锁者续作，后至让位；本正典不授权任何后至席抢修抢推（v1.1 补·CONF-6）。

## §一 · 推送正典（八步·固定序·**缺步即未推送**）

| 步 | 内容 | 机械凭据 |
|---|---|---|
| **P1 对齐先行** | fetch origin→origin/main 读数留痕；non-fast-forward＝重对齐，禁盲推 | 推前 fetch 留痕 |
| **P2 born-clean 前检** | 候选件本地**绿判四件套**（EXIT rc0／日志 Closed 无 Error／vo 魔数 `436f7121000160bc`／vo 新于 v）＋gate1/4ext/6 前闸＋gate5 path-probe（处方库 RX-03 同款·fresh json） | 前闸 rc=0 |
| **P3 点名提交** | git add 仅点名路径→staged 数量硬断言→GPG 签名 commit（英文·零黑话零内部语·**commit message 尾注处方引用号 `Rx: RX-xx`〔修〕/`-`〔非修〕**＝R4 引用号机检载体） | staged 数＋签名＋Rx 注 |
| **P4 保护舞步六步** | GET 快照→PUT relax→push origin HEAD:main→PUT restore→GET 复验→全程留痕；任何一步失败先复保护再重试；**舞步单飞（持锁者续作·防双席竞态保护面）＋重试上限 3 次·越限即停升格** | 六步留痕＋轮次计数 |
| **P5 缓存回写** | vo＋_X.vobuild.md5 侧车＋_build_logs 落信任缓存（本地面·不入 git） | 侧车三查过 |
| **P6 推后双验** | origin/main head==pushed sha＋Set CI (main) 新炉触发确认 | 双验读数 |
| **P7 盯炉四证** | **四证一律 gh/api 直读＋日志行族锚留痕（禁自报）**：COQCHK_ALL_PASS＋gate2 CLEAN＋gate5 SELF-HIT PASS＋gate7 0/0 **且 gate7_extract_baseline.json pin md5 未变同验**——四证齐＝全绿上岸；新红→§二 | 四证原文引＋pin 同验 |
| **P8 进展申报＋对答案** | order 行数不减·compiled=N——**由 apply 席或独立席复核（对推前态记账·VERIFIED not declared）**＋观测哨 keep/discard＋经验沉淀（exp_append/bank） | 复核记账行＋哨判 |

## §二 · 修复正典（七步·固定序·**缺步即未修复**）

| 步 | 内容 | 机械凭据 |
|---|---|---|
| **R1 首红定谳** | 红炉日志全读→三值定谳：**基建红**（同因重烧一次成功且树面零变化＝rerun 有效）／**内容红**（人修）／**UNCLASSIFIED**（判据不足→升格人工裁决·禁自归类）——父 run 同位同因对照读数为凭 | 定谳行＋父 run 读数引 |
| **R2 §14 分类＋入册** | 瞬态→rerun；确定性→错误类 append errors/registry.json（dated·病案＋doctor 签名）。**无登记不修**；入册行带 R3-R7 完成状态字段（**入册≠收口·全步完成才销案**） | 登记册 diff＋状态字段 |
| **R3 根因定谳** | 逐件通道分类（泄露三通道/提取面）·paths-not-contents 取证·行号锚 | 根因表 |
| **R4 处方引用** | 修法必须引用 prescriptions.md 现有处方；库无此病→先成新处方（dated 入库·provisional 可即时用但受 §三约束）再修。**禁自由发挥**；引用号机检载体＝P3 commit 尾注 `Rx: RX-xx` | 处方引用号 |
| **R5 沙箱修复** | 绿盘冻结（已绿件禁触）·首动作铁律（首编译排机械步·cw-wf-dispatch §〇·八同形）·温控包裹（cpu_guard v3 正典形）·切片预算（发数恰尽即冻·条款 M 同形） | 逐炮账 |
| **R6 复验→推送** | 本地四闸复验（同 P2 面）→**推送走 §一 全八步**（P1-P8·无捷径） | 前闸 rc＋八步留痕 |
| **R7 收口** | 四证＋PRM 五点链（score/route/ledger/--state）＋经验卡回灌（新处方获验证炉实证→升正典处方·去 provisional） | PRM admitted |

## §三 · 处方库（prescriptions.md）

- 修复的唯一合法修法来源。每条处方＝**判例三段链**（病灶态→处方态→验证态）＋适用签名＋禁手清单＋出处锚（锚到实证面·白皮书类引 CI 操作白皮书正本路径＋行号）。
- **provisional 处方可用律（v1.1·解 CONF-2 死锁）**：新病无验证态时，provisional 处方**可用于修复**，但其首次推送面应用必须双席复核（处方案＋修件案分席）且下一炉即为验证炉——验证过→升正典；验证败→处方回炉或废。**禁令原义不变**：无处方之修仍是违规，provisional 解的是"新病准入"不是"免验证"。

## §四 · 偏离处置

- 审计判 偏航/假绿→升格波主/用户→回改正道 或 dated 修正案更新正典。
- 正典不自洽处（执行席读出两义）→ 即报波主，禁席内自释。

## §五 · v1.2 待修队列（dated 2026-12-19·对抗审余款）

1. **CONF-1（裁决权在用户）**：白皮书"禁直推走 PR"vs 本正典 P4 relax 舞步直推——两条道并存有史（PR 道＝PRB2 判例·直推道＝收官役七舞判例）。**待用户裁：正典主道选哪条（另一条降为用户特批例外道）**。
2. MISS-1 rerun 正典形／MISS-2 PR 回收正典／MISS-3 回滚正典形——三节待铸（素材在案·下一正典波）。
3. 其余 AMB 面微调随 v1.2 一并（AMB-5/6/7 已在 v1.1 术语锚中部分消化）。

—— CANON v1.1 落盘 20261219·波主铸·承 canon-reviewer 31 条对抗审·anchors v8 随刷 ——

## 20261222 RSIREV 修订增订（复盘十教训法典化·SETCI-RSI-RSIREV-001）

> 依据：派发席复盘《RSI 系统嵌入 CI 的意义与效果》十教训 L1-L10 法典化——内容唯一源=`D:/CI/RSI-SetCI/waves/SHARED-BRIEF-RSIREV-20261222.md` §2（D-a 律·禁自造）；处方引用=RX-19/20/21（`system-core/prescriptions.md`·2026-12-22·PROVISIONAL）·病册引用=E19/20/21（`system-core/errors/registry.json`）。本块=dated 追加形：**既有行零字节改动**（追加前 6032B·md5 164d48ef0a9e47fbded352df731e162a；diff 自证见 `work/rsirev-20261222/receipt-R3-canon.md`）；正典修订律（dated 修正案＋anchors 重算）遵——anchors 重算留 canonize 收口。零编译（D-k·本波唯一 CPU=派发席 builder）。

- **RSIREV-1 · A 规则 gate 语义（L1/L2·RX-19·E20）**：Separate Extraction 提取名单=程序常量（Definition/Fixpoint/Function/Instance/Record）；证明常量（Theorem/Lemma/Corollary/Proposition/Example）出范围——提取=代码生成·证书非代码·证书证据=内核 Qed 本身；巨数 N 字面量（factorial 260k≈147 万位）=百万构造器节点术语图，Build 型检查读结构快而提取代码生成全树遍历＋印制慢，两腿成本天差地别（L2）。配套 B 规则：透明 Defined vm_compute 证明体 Qed 封印（透明证明体=全归一化计算项·提取遍历即爆炸·lw381_rev_* 八条实证）。一手锚：pre-A 炉 b34→b40→b42 精确 30min/件帽烧 vs 炉四 run 50745713072 @a609d6f7 gate7 1h48m 零帽烧·GATE7-BASELINE-WRITTEN skip_hits=1558/1615；EXP-20261221-0088；receipt-R2-prescriptions.md。
- **RSIREV-2 · dep 链分区波律（L4·RX-20·E19）**：依赖闭包席按「链」分区禁按「件」分区——共享闭包链由链主串行单槽持有（链锁文件在案·兄弟席停链守候·链 rc0 收据全链共享）；按件分区并行互编译互踩=最后写者胜＋截断废件 bad object＋90 coqc 同树。一手锚：升级四 w-dep-24 共享链互踩裁决（dwfq-0ec86a7e-4·简报 §6 D-n）；EXP-20261222-0023/0024 同律账；receipt-R1-registry.md·receipt-R2-prescriptions.md。
- **RSIREV-3 · 单发持续炮规则（L5·RX-20）**：热 bounce（96-97C 积热地板·guard 占空 20-25%）下帽杀重试永不收敛（coqc 无检查点·每杀从零）——大炉终态后走单发持续炮一次到底（2700s 帽·禁中途重试）；弹则 DEFER＋GAP（判据链三件齐：guard 挂起日志＋有效算力未收敛＋stderr 零诊断）。一手锚：升级二 w-dep-20 12 发热 bounce 零累积（dwfq-0ec86a7e-2）＋升级三 w-dep-35 laur_extract 帽墙 45min 单发批准（dwfq-0ec86a7e-3·简报 §6 D-n/D-x）。
- **RSIREV-4 · born-compile 前置腿三闸（L3/L9·RX-21·E21）**：凡入推送宇宙 .v 必过三闸：①文件名合法性静态闸（stem 合 `^[A-Za-z][A-Za-z0-9_]*$`·连字符=非法标识符·文件名即标识符）②树映射真编译 rc0（依赖拓扑序·doorb 字母序错位判例）③gate4+gate6 本地树级正典（词面禁则＋五字段别名＋Prop 普查）——三闸齐=推前门禁；洗波 G2 词面扫不含编译模拟不含树级正典=双闸缺口（43/50 漏网率·元教训 L9 升格：前置腿三闸=洗波标准闸）。一手锚：前置腿拦截 45 非法名＋43/50 分诊（pr105wash）；EXP-20261221-0089；receipt-R1-registry.md（E21 条目）。
- **RSIREV-5 · 哨文件绑 run 律（L7）**：炉哨 state json 文件名必随 run 派生（furnace-state-v2/v3/p4.json 形）＋波内门控 STATE 常量同步指当前 run 文件；陈迹假门红（age 吻合假 failure 而炉实 in_progress）禁作判据——疑义即 API 直判，一手优先于哨文件陈迹。一手锚：EXP-20261221-0089（哨 v2/v3 文件绑 run·REPAIR43 v1 停点）；炉四 run 50745713072 哨命名形；receipt-R2-prescriptions.md。
- **RSIREV-6 · 升级裁决主循环确认（L8·E19 案）**：升级→裁决→复活=治理主循环（正典确认·非旁路）：升级席证据链三件齐（guard/日志留痕＋md5＋零诊断）→派发席裁决即生即效→席复活续走→判据链入典；裁决五件套形态=调闸令＋串行单槽＋单发持续炮＋DEFER 兜底＋判例入典；升级席禁自造裁决（单席无权改帽/改闸/改编制）·派发席在线=波时效依赖（如实）。一手锚：四升级链 w-dep-19/20/35/24（dwfq-0ec86a7e-1/2/3/4）；E19 case 字面（governance main loop, L8＋five-piece shape·本席直读 registry 验）；receipt-R1-registry.md。

—— RSIREV dated 修订块落盘 20261222·R3-canon 席铸·batch=SETCI-RSI-RSIREV-001·正典版本进位 v1.3 候（标题行升版留 canonize 收口·本块禁触既有行）·L1-L10 全量在典（L6 调闸令形随 RSIREV-6 五件套·L10 md5 双值口径随一致性审计 D-l）——
