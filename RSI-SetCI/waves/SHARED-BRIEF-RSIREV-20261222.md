# SHARED-BRIEF-RSIREV · SETCI-RSI-RSIREV-001 RSI 系统自我修订波共享数据文档（2026-12-22·派发席铸·唯一上下文源）

## §0 波身份与对象
- 波=batch=SETCI-RSI-RSIREV-001·修订对象=RSI 系统五组件（D:/CI/RSI-SetCI 域·自源护册·就地修订正道）+共享简报 v2 增订
- 源驱动=派发席复盘《RSI 系统嵌入 CI 的意义与效果·复盘》（20261221 夜班 30h/5 炉/3 波/4 升级全链一手数据）
- 域架构判例：RSI-SetCI 系文件 src=库内自指护册——就地修订=正道；builder 重建后索引刷新

## §1 复盘结论（全文承继·修订的依据）
**结论**：RSI 嵌入=治理层价值压倒性（失败诊断 30min 内/跨席冲突分钟级裁决/零盲推/前置腿拦截 45 名+43 伤）·自动化层中性（CI 速度=三捷径功）·成本层有真实负分（token 失控）。**系统自证**：今夜所有大负分全部被系统自己转化为新律文入库——递归自改进论题活体自证。

## §2 十教训法典（L1-L10·修订的内容本体）
- **L1 提取范围政策（A 规则）**：Separate Extraction 名单=程序常量（Definition/Fixpoint/Function/Instance/Record）；证明常量（Theorem/Lemma/Corollary/Proposition/Example）出范围——提取=代码生成·证书非代码·证书证据=内核 Qed 本身。实证：factorial_block_* 证书面 N 字面量百万节点术语图（factorial 近 260k≈147 万位）代码生成遍历 30min/件×8=240min/炉 纯烧。配套 B=透明 Defined vm_compute 证明→Qed 封印（透明证明体=全归一化计算项·提取遍历即爆炸·lw381_rev_* 八条实证 rc0）。
- **L2 数字面量术语图爆炸**：巨数（factorial 260k≈147 万位）的 N 二进制表示=百万构造器节点——Build 类型检查读结构快·提取代码生成全树遍历+印制慢——两腿成本天差地别（ Build 26-38min vs 提取 30min/件 帽烧）。
- **L3 born-compile 前置腿三闸**：凡入推送宇宙 .v 必过①文件名合法性静态闸（stem 合 `^[A-Za-z][A-Za-z0-9_]*$`·连字符=非法标识符·45 连发）②树映射真编译 rc0（依赖拓扑序·doorb 字母序错位判例）③gate4+gate6 本地树级正典（词面禁则+五字段别名+Prop 普查）——洗波 G2 词面扫不含编译模拟也不含树级正典=双闸缺口（43/50 漏网率实证）。
- **L4 dep 席按链分区律**：依赖闭包席必须按「链」分区禁按「件」分区——共享闭包链（zzm1_gauss→…→laur_extract→step/build_n*）被 4 席并行互编译互踩=最后写者胜+截断废件 bad object+90 coqc 同树三证——正形=链主串行单槽（一席一链一次权威链炮·兄弟席停链守候·链 rc0 收据全链共享）。
- **L5 占空比不收敛定律**：热 bounce（96-97C 积热地板·guard 占空 20-25%）下帽杀重试**永不收敛**（coqc 无检查点·每杀从零）——正形=大炉终态后**单发持续炮一次到底**（2700s·禁中途重试）·弹则 DEFER+GAP（判据链三件：guard 挂起日志+有效算力未收敛+stderr 零诊断）。
- **L6 guard 并发死锁**：多席各自 LoadLimit 判**全局**负载→全机永>阈→全员互等（16 炮闸前冻结实证）——正形=派发席调闸令（LoadLimit 60→92·TempLimit 硬线不动）+dep 族 bank 序串行。
- **L7 哨文件绑 run 律**：炉哨 state json 文件名必随 run 派生（furnace-state-v2/v3/p4.json）+波内门控 STATE 常量同步指当前 run 文件——陈迹假门红判例（age 吻合假 failure 而炉实 in_progress）；疑义即 API 直判（一手优先于哨文件陈迹）。
- **L8 升级裁决通道=治理主循环**：四次升级（16 炮死锁/12 发热 bounce/laur_extract 帽墙/共享链互踩）派发席分钟级裁决·席即复活——升级→裁决→复活=治理主循环·派发席在线=波时效依赖（如实）。
- **L9 洗波双闸缺口（元教训）**：43/50 漏网率实证——洗波规程修订候令=凡入推送宇宙 .v 必过 born-compile+gate4+gate6 三闸（前置腿三闸升格为洗波标准闸）。
- **L10 共享简报跨波复用+md5 双值口径**：SHARED-BRIEF-REPAIR 99.01% 双波同引=缓存命中最大化正形；md5 漂移=行尾/编码口径差（S 字节数吻合=内容同）——**席位实测盘面口径优先**·简报标注双值。

## §3 修订靶图（教训→组件→文件→形态）
| 靶 | 组件文件 | 修订内容 | 形态 |
|---|---|---|---|
| R1 | `system-core/errors/registry.json` | 先同步 attn 活体（E1-E18 全量·vault 现为 E1-E11 陈迹）→续铸 **E19** guard-concurrency-deadlock（L6）/**E20** extraction-numeral-termgraph-burn（L1/L2）/**E21** wash-dual-gate-gap（L3/L9） | registry 条目 schema 照 E14-E18 现形 |
| R2 | `system-core/prescriptions.md` | 先同步 attn 活体（RX-01..18 全量）→续铸 **RX-19** 提取范围政策（A 规则+B 封印·L1/L2）/**RX-20** dep 链分区+单发持续炮（L4/L5）/**RX-21** born-compile 前置腿三闸（L3/L9） | RX 条目格式照 RX-11..18 现形（ dated 入库·判据三段链） |
| R3 | `docs/CANON.md` | dated 修订块 v1.3→：A 规则 gate 语义+链分区波律+单发持续炮规则+born 三闸+state 绑 run（L1-L7 法典化） | dated 追加形（照 v1.1 CONF 前例） |
| R4 | `templates/T1-repair-redfurnace.dwf.ts`＋`T2-push-canon.dwf.ts` | T1 加 born-compile 前置腿三闸脚注+链分区编制律；T2 加 LoadLimit 92 调闸令形+升级串行单槽裁决形 | 注释级增注（模板本体结构不动） |
| R5 | `docs/USAGE.md`＋`docs/README-HANDOFF-v5.md` | USAGE 加 dep 闭包链主协议段；HANDOFF 加 20261221-22 三波战役续段（push61/repair43/pr105wash·A+B·炉四四证） | dated 追加形 |
| R6 | `waves/SHARED-BRIEF-REPAIR.md` | v2 dated 增订：L1-L10 提炼入纪律串尾部（未来修复波直接继承）——注意：既有波已按 8db1e6d41d 口径引用完毕·增订段标注 v2 20261222 不溯往 | dated 追加形 |

## §4 一致性纪律（R1-R6 交叉校验）
- E 号/RX 号不得与 attn 活体现存冲突（先读活体定谳现役顶号）
- registry 条目=病类+doctor_signature+处方引用（RX 号）；RX 条目=判据三段链（病灶态→处方态→验证态）+PROVISIONAL 标注
- CANON 追加形=零字节改动既有行；templates 增注=注释级不动本体；brief v2=尾部追加不溯往
- 全部修订后：一致性审计席交叉校验（号/引/格式）→builder 重建 --check 双绿→canonize 收口

## §5 场地与回执
- 席位回执=`D:/ComplexAnalysis/attn/_setci-rsi-20261216/work/rsirev-20261222/receipt-<席名>.md`（vault 外工作位·防 builder 清洗）＋工作输出同目录
- attn 活体源=`D:/ComplexAnalysis/attn/_setci-rsi-20261216/`（system-core/prescriptions.md 为 RX-01..18 全量正本·同步源）
- 回执五件套：typed standards+verdict 行+exp_append（batch=SETCI-RSI-RSIREV-001）+prm_feedback={path,count}+MCP 消费登记

## §6 纪律串（byte-frozen·仅引证行可复述）

-----BEGIN RSIREV-DISCIPLINE-STRING v1 (frozen 2026-12-22)-----
D-a 修订本体=复盘十教训 L1-L10 法典化（L1 提取范围政策/ L2 数字面量术语图爆炸/ L3 born-compile 前置腿三闸/ L4 dep 席按链分区/ L5 占空比不收敛单发持续炮/ L6 guard 并发死锁调闸 92/ L7 哨文件绑 run/ L8 升级裁决主循环/ L9 洗波双闸缺口/ L10 简报跨波复用 md5 双值口径）——教训全文见本简报 §2·席位以 §2 为唯一内容源禁自造。
D-b 域架构判例：RSI-SetCI 系文件 src=库内自指护册——就地修订=正道；attn 活体（D:/ComplexAnalysis/attn/_setci-rsi-20261216/）为 RX-01..18/E1-E18 全量正本=同步源；修订序=先同步活体全量进 vault→再续铸新号（禁在陈迹上续铸）。
D-c 号律：E 号/RX 号先读 attn 活体定谳现役顶号（现役=RX-18/E18）→新号顺延（RX-19/20/21·E19/20/21）·禁与活体冲突。
D-d registry 条目 schema 照 E14-E18 现形（病类/id/doctor_signature/处方引用/dated）；RX 条目=判据三段链（病灶态→处方态→验证态）+`PROVISIONAL`（未验证炉实证前）+dated+席名。
D-e CANON 追加形=dated 修订块·既有行零字节改动；CANON 裁决序=红线律白皮书＞contract.json＞CANON＞单波 WAVE-ORDER＞席位 ask。
D-f templates 增注=注释级（模板本体结构不动·修订协议§八遵）·T1 加 born-compile 前置腿+链分区·T2 加调闸令形+串行单槽裁决形。
D-g USAGE/HANDOFF 增订=dated 追加形·HANDOFF 链已有 20261221 续段（派发席已落）→你席只补 USAGE 段（dep 闭包链主协议+调闸令形）。
D-h SHARED-BRIEF-REPAIR v2 增订=尾部 dated 追加（L1-L10 提炼+单发持续炮规则+链分区律）·既有波按旧 md5 口径引用完毕不溯往·增订标注 v2 20261222。
D-i PRM 三席内嵌：pack1（≤6 修订面抽样）→fcast1 盲预→oj1 独立复核→score/route/ledger（domain=SETCI-RSI-RSIREV-001·不合=【不适用登记】）。
D-j 回执五件套：typed standards+verdict 行+exp_append（batch=SETCI-RSI-RSIREV-001）+prm_feedback={path,count}+MCP 消费登记（含不适用登记）·MCP 优先 skills_list/skills_get/capability_index/exp_list/exp_append/prm_*。
D-k fail-loud+paths-not-contents+零 CPU 席零编译（本波=文档修订波·唯一 CPU=builder 重建由派发席执行）。
D-l 一致性审计席交叉校验：E 号/RX 号对活体顶号+1 顺延·registry↔prescriptions 交叉引用（E 条目引 RX 号·RX 条目引病类）·CANON 追加块零字节改旧行·templates 增注注释级·builder 重建 --check 双绿 0 drift 0 orphans。
D-m 复盘结论全文（修订依据·全体席位必读）：RSI 嵌入 30h/5 炉/3 波/4 升级实证——治理层价值压倒性（每红 30min 内一手定谳·四次升级分钟级裁决·零盲推·前置腿拦截 45 非法名+43/50 编译伤）·自动化层中性（Build 26-38min=三捷径功·非 RSI）·成本层真实负分（REPAIR43-002 1.47B tokens+PR105WASH 930M tokens·热 bounce 重试循环放大+rate_limit 暂减缓放重复上下文）。系统自证=今夜所有大负分全部转化为新律文入库（递归自改进活体自证）。反事实对照：无 RSI 的同批推送≈45 非法名逐炉红+gate4/gate6 盲推红+八件 240min 帽烧永续+43 件从未编译盲推——数天数炉级损失。
D-n 四升级裁决链（治理主循环活体账·L8 全文）：升级一 w-dep-19（16 炮 LoadLimit 闸前互等）→裁 LoadLimit 60→92+bank 序串行+GAP-1 简报 md5 双值（席位实测口径优先）+GAP-2 driver g6 键修复+Prop 盲区披露令；升级二 w-dep-20（12 发热 bounce 零累积）→裁炉息窗+92 闸及你+45min 单发长炮+DEFER 兜底+占空比不收敛定律入典；升级三 w-dep-35（laur_extract 1500s 帽墙）→裁 45min 单发批准+竞速/静默闸双检+波级 dep 闭包单发例外规则立；升级四 w-dep-24（4 席共享链互踩·最后写者胜+截断废件+90 coqc 同树）→裁串行单槽链主任命（w-dep-24 权威·链锁文件+兄弟停链+2700s 例外沿引）+波设计缺陷派发席认领（dep 席按件分区错·应按链分区）。
D-o R1 registry-mint 席全规格：①同步序=读 attn 活体 `D:/ComplexAnalysis/attn/_setci-rsi-20261216/system-core/errors/registry.json`（E1-E18 全量正本）→整文覆写 vault `D:/CI/RSI-SetCI/system-core/errors/registry.json`→再续铸。②E19 新条目内容锚：id=E19-guard-concurrency-deadlock·病类=多席各自 LoadLimit 判全局负载互等冻结（16 炮闸前实证·w-dep-19 升级+派发席 92 调闸令解）·doctor_signature=「≥2 席 guard 同时冷却挂起+全机 LoadPercentage 持续>阈+零 coqc 诊断」·处方引 RX-20。③E20 新条目内容锚：id=E20-extraction-numeral-termgraph-burn·病类=证书面证明常量入提取名单→巨数 N 字面量术语图代码生成遍历帽烧（factorial_block_* 30min/件×8=240min/炉·b34/b40/b42 30min 间隔活证据）·doctor_signature=「coqc stderr 零字节+driver.v 30min 级 mtime 间隔+帽杀 rc=-9」·处方引 RX-19。④E21 新条目内容锚：id=E21-wash-dual-gate-gap·病类=洗波词面扫不含 born-compile 模拟与 gate4/gate6 树级正典→43/50 漏网（非法名 45+编译伤 30+Prop 面）·doctor_signature=「 born-compile 前置腿红而洗波五闸全绿」·处方引 RX-21。
D-p R2 prescriptions-mint 席全规格：①同步序=读 attn 活体 `system-core/prescriptions.md`（RX-01..18·611 行正本）→整文覆写 vault→再续铸。②RX-19 内容锚（提取范围政策·A 规则+B 封印）：病灶态=证书面证明常量入 Separate Extraction 名单→巨数 N 字面量（factorial 260k≈147 万位）术语图代码生成遍历帽烧 30min/件×8=240min/炉；处方态=提取名单过滤为程序常量（Definition/Fixpoint/Function/Instance/Record）+证书证明 Qed 封印（透明 Defined vm_compute=提取遍历爆炸源·lw381_rev_* 八条实证）；验证态=炉四 50745713072 四证全绿（gate7 skip 1558/1615·零帽烧·GATE7-BASELINE-WRITTEN A 规则代际）。③RX-20 内容锚（dep 链分区+单发持续炮）：病灶态=dep 席按件分区→共享链 4 席互踩（最后写者胜+截断废件+90 coqc 同树）+热 bounce 占空比 20%×帽杀零检查点=重试永不收敛（12 发零累积实证）；处方态=按链分区（链主串行单槽·链锁文件·兄弟停链）+大炉终态后单发持续炮 2700s 一次到底+弹则 DEFER+GAP；验证态=PROVISIONAL（候链主串行收口炉证）。④RX-21 内容锚（born-compile 前置腿三闸）：病灶态=洗波双闸缺口 43/50 漏网（45 非法名+编译伤+gate4/gate6 伤全穿闸）；处方态=文件名合法性静态闸+树映射真编译 rc0+gate4/gate6 本地树级三闸齐；验证态=前置腿实证 45 拦+43 分诊·PROVISIONAL 候炉证。
D-q R3 CANON-mint 席全规格：dated 修订块追加形（既有行零字节改动）——块题=`## 20261222 RSIREV 修订增订（复盘十教训法典化·SETCI-RSI-RSIREV-001）`；条目=A 规则 gate 语义（提取名单=程序常量·证明常量出范围·证据=内核 Qed）+dep 链分区波律+单发持续炮规则（热 bounce 不收敛定律）+born-compile 前置腿三闸+哨文件绑 run 律+升级裁决主循环确认——每条带 L 号引用与一手锚（炉 run id/席回执路径）。
D-r R4 templates-mint 席全规格：T1-repair-redfurnace.dwf.ts 尾部增注=`## 修订增注（20261222·RSIREV）`三条（born-compile 前置腿三闸入修复波标准腿·dep 闭包按链分区编制·单发持续炮例外 2700s）；T2-push-canon.dwf.ts 尾部增注=同形三条（调闸令形 LoadLimit 92+升级串行单槽裁决形+哨文件绑 run）——注释级不动本体结构（模板修订协议遵）。
D-s R5 usage-handover 席全规格：USAGE.md 追加 dated 段=`## dep 闭包链主协议（20261222·RSIREV）`（链主串行单槽+链锁文件+2700s 例外+92 调闸令形四条）；README-HANDOFF-v5.md 追加 dated 段=`## 20261221-22 三波战役续段`（push61 四证收官+repair43 修复账+pr105wash 判定波·A+B 政策+16 件认证 R475..R490+基线 1558/1615 Rx-C 候晋升）。
D-t R6 brief-mint 席全规格：SHARED-BRIEF-REPAIR.md 尾部 dated 追加=`## v2 增订（20261222·RSIREV·L1-L10 提炼）`——纪律串尾部追加 L1-L10 提炼条款+单发持续炮规则+链分区律（既有波按旧口径 8db1e6d41d 引用完毕不溯往·增订段标注 v2）——注意此文件非本波纪律串·系修复波共享简报（增订供未来修复波直接继承）。
D-u 一致性审计席校验清单（逐条打勾制）：①E 号=19/20/21 且与 attn 活体 E18 顶号顺延②RX 号=19/20/21 且与活体 RX-18 顶号顺延③registry 每条目处方引 RX 号存在④RX 每条判据三段链齐⑤CANON 追加块既有行零改动（diff 校验）⑥templates 增注=注释级（本体结构 diff 零）⑦brief v2=尾部追加（既有字节零改动）⑧USAGE/HANDOFF 追加段 dated 在⑨vault↔attn system-core 同步字节核（除新增号外逐字同）⑩builder --check 双绿 0 drift 0 orphans。
D-v 证据锚全块（全体席位引证统一口径）：炉三 run 50699797361 @0088e381（Build 红=order 拓扑序·cancel 202 在途）；炉四 run 50745713072 @a609d6f7（四证全绿·07:05→12:18Z·5h13m·compiled=3 skipped=1612 fail=0·gate7 skip 1558/1615·GATE7-BASELINE-WRITTEN·G5 CLEAN·COQCHK_ALL_PASS·gate7 1h48m 零帽烧）；main 链=0088e381→f6a784fc（他席）→c27eeb25（他席）→c58a10a9（PR #105 tick-dedup 并·他席）→a609d6f7（A+B 本波 tip）；提交链=c99f789（16 件+双册 R475..R491）→46f3d1f（gate4 正典 fixup）→0088e381（拓扑序）→17f2cdb（zt95 摘除）；EXP=20261221-0088/0089+20261221-0060..0071+20261222-0008；升级裁决=不可reswe dwfq-0ec86a7e-1/2/3/4；收据盘=D:/CI/RSI-SetCI/revision-20261222/；attn 活体源=D:/ComplexAnalysis/attn/_setci-rsi-20261216/。
D-w vault↔attn 同步逐步命令形（R1/R2 席照抄）：①`python -I` 读 attn 活体全量→②整文覆写 vault 同名文件（`D:/CI/RSI-SetCI/system-core/errors/registry.json` 与 `system-core/prescriptions.md`）→③续铸新号（E19-21/RX-19-21 内容锚见 D-o/D-p）→④同步回 attn 活体（覆写回·使两侧终态字节同一·新增号双向在）→⑤diff 核验=除新增号段外逐字节同。
D-x 升级裁决链精义（L8 扩·四裁共同形态）：升级席证据链三件齐（guard/日志+md5+零诊断）→派发席裁决即生即效→席复活续走→判据链入典——形态=「调闸令+串行单槽+单发持续炮+DEFER 兜底+判例入典」五件套；升级席禁自造裁决（单席无权改帽/改闸/改编制——D-ad 正形）。
D-y PRM 链细则：pack1 组包=每修订靶抽 1 面（R1-R6 各一面=6 面）；fcast1 盲预注册=只读 pack 禁读修订面·预测 PASS/RED/UNSURE+理由·md5 自钉；oj1 独立复核=先自判后对照 fcast·判定行写 oj 记录；score/route/ledger=MCP 面（prm_score→prm_route→prm_ledger domain=SETCI-RSI-RSIREV-001·不合=【不适用登记】CLI 面=记入账面收口）。
D-z 回执五件套 worked 例（R2 席形）：`repair43?rx-mint：RX-19/20/21 三条 dated 入库·同步序 vault←attn 活体全量（RX-01..18 不丢）·判据三段链齐·PROVISIONAL 标注`＋typed standards{skillsLoaded:['rocqwash-mcp-calling'],cardsRead:['EXP-20261221-0088','EXP-20261221-0089'],triageNotes:'同步序先行·新号顺延核'}＋exp_append(batch=SETCI-RSI-RSIREV-001)＋prm_feedback={path:'findings/rx-mint.json',count:3}＋MCP 消费登记。
D-aa DEFER 两轮协议（L4/L5 兜底出口）：一轮=本波 QUALIFY-DEFER+GAP（判据链齐）；二轮=修复波二轮（链主串行+单发持续炮 2700s+帽延逐错轮制）·仍弹=终局 DEFER（三色账如实）——DEFER 非失败=行动序原料（GAP=下一波工单）。
D-ab 炉四四证证据块（终局态全体引证）：run 50745713072 @a609d6f7 completed success（07:05→12:18Z·5h13m）——CACHE-BUILD-SUMMARY compiled=3 skipped=1612 fail=0；GATE4-GREEN；GATE6-GREEN files=1615；GATE7-GREEN modules=1615＋GATE7-BASELINE-WRITTEN skip_hits=1558/1615（A 规则代际新基线铸出）；GATE5-VERDICT CLEAN（token 0 digest 0 SELF-HIT pass）；COQCHK_ALL_PASS；gate7 全程 1h48m 零 1800s 帽烧（A 规则+B 手术实证闭环——对照 pre-A 炉 b34→b40→b42 精确 30min/件）。
D-ac Rx-C 基线晋升随批令（R2 席附加义）：炉四新基线（skip_hits=1558/1615·含 16 落岸件 closure_fps）按 Rx-C 五步随下批推岸=下炉 57 冷提转 SKIP——五步=下载 gate7-extraction-windows 件→验 GATE7-BASELINE-WRITTEN 行→sha256→字节同一晋升 scripts/gates/gate7_extract_baseline.json→契约 pin 重钉。
D-ad 席位责任矩阵（R1-R6 逐席全规格·与 §3 靶图互查）：R1 registry-mint=同步序（D-w）+E19/20/21 铸（D-o 内容锚）+一致性①；R2 prescriptions-mint=同步序+RX-19/20/21 铸（D-p 内容锚）+Rx-C 随批令（D-ac）+一致性②④；R3 CANON-mint=dated 块铸（D-q 六条目）+一致性③⑤；R4 templates-mint=T1/T2 增注（D-r 三条+两条）+一致性⑥；R5 usage-handover=USAGE/HANDOFF 追加（D-s 两段）+一致性⑧；R6 brief-mint=SHARED-BRIEF-REPAIR v2 尾部追加（D-t L1-L10 提炼）+一致性⑦——每席回执附自检清单打勾制（D-u 十条）。
D-ae 波身份与回执例（正形对照）：batch=SETCI-RSI-RSIREV-001；席位名=R1-registry/R2-prescriptions/R3-canon/R4-templates/R5-usage/R6-brief/audit-一致性/PRM-pack1/fcast1/oj1/canonize；回执判定行例=`rsirev·R1-registry：attn 活体 E1-E18 同步入 vault·E19/E20/E21 三条续铸（dated 20261222·PROVISIONAL）·一致性①④打勾`；exp_append 收官行例=`batch=SETCI-RSI-RSIREV-001·RSIREV 修订波收官：五组件修订齐·一致性审计十条全勾·builder 双绿`。
-----END RSIREV-DISCIPLINE-STRING v1-----

## §7 KPI 行（实测·回填）
| 项 | 值 |
|---|---|
| S = 纪律串字节（markers 间·含尾换行） | 13949 |
| md5 of S（含尾换行） | 3c5461d2d8db59ad288ffb4bc888ebb1 |
| P = 引证行字节 | 133 |
| 设计命中率/席 | 99.06% (S=13949B·P=133B) |
